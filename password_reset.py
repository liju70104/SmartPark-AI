import os
import re
import time
import secrets
import hashlib
import hmac

from flask import (
    request,
    session,
    render_template,
    redirect,
    url_for
)

from werkzeug.security import generate_password_hash

from security import (
    generate_otp,
    hash_otp,
    verify_otp,
    verify_captcha,
    send_email_otp
)


OTP_EXPIRY = 300
MAX_ATTEMPTS = 5
COOLDOWN = 60
RATE_WINDOW = 900


def init_tables(c):

    c.execute("""

        CREATE TABLE IF NOT EXISTS password_reset_challenges (

            id TEXT PRIMARY KEY,

            user_id INTEGER,

            email_key TEXT NOT NULL,

            otp_hash TEXT NOT NULL,

            expires_at INTEGER NOT NULL,

            attempts INTEGER NOT NULL DEFAULT 0

        )

    """)

    c.execute("""

        CREATE TABLE IF NOT EXISTS password_reset_limits (

            scope TEXT NOT NULL,

            identity TEXT NOT NULL,

            requested_at INTEGER NOT NULL

        )

    """)


def rate_allowed(c, scope, identity, limit, now, cooldown=0):

    c.execute("""

        DELETE FROM password_reset_limits

        WHERE requested_at < ?

    """, (now - RATE_WINDOW,))


    row = c.execute("""

        SELECT COUNT(*), MAX(requested_at)

        FROM password_reset_limits

        WHERE scope = ?

        AND identity = ?

        AND requested_at >= ?

    """, (
        scope,
        identity,
        now - RATE_WINDOW
    )).fetchone()


    count, latest = row


    if count >= limit:

        return False


    if latest is not None:

        if now - latest < cooldown:

            return False


    c.execute("""

        INSERT INTO password_reset_limits

        (scope, identity, requested_at)

        VALUES (?, ?, ?)

    """, (scope, identity, now))


    return True


def install_password_reset(app, db):

    def identity_key(value):

        key = app.secret_key

        if isinstance(key, str):

            key = key.encode("utf-8")


        return hmac.new(

            key,

            value.encode("utf-8"),

            hashlib.sha256

        ).hexdigest()


    def page(stage, message="", success=False):

        response = app.make_response(

            render_template(

                "password_reset.html",

                stage=stage,

                message=message,

                success=success,

                site_key=os.getenv(
                    "TURNSTILE_SITE_KEY", ""
                )

            )

        )

        response.headers["Cache-Control"] = "no-store"

        return response


    @app.route(
        "/forgot-password",
        methods=["GET", "POST"]
    )
    def forgot_password():

        if request.method == "GET":

            return page("email")


        email = request.form.get(
            "email", ""
        ).strip().lower()

        captcha = request.form.get(
            "cf-turnstile-response", ""
        )

        now = int(time.time())

        ip_key = identity_key(
            request.remote_addr or "unknown"
        )


        with db() as c:

            c.execute("BEGIN IMMEDIATE")

            init_tables(c)

            allowed = rate_allowed(
                c, "request_ip", ip_key, 15, now
            )

            c.commit()


        if not allowed:

            return page(

                "email",

                "Too many requests. Try again later."

            ), 429


        if not verify_captcha(captcha):

            return page(

                "email",

                "CAPTCHA verification failed."

            ), 400


        if (
            len(email) > 254
            or not re.fullmatch(
                r"[^@\s]+@[^@\s]+\.[^@\s]+",
                email
            )
        ):

            return page(
                "email",
                "Enter a valid email address."
            ), 400


        email_key = identity_key(email)

        challenge_id = secrets.token_urlsafe(32)

        otp = generate_otp()

        user_id = None


        with db() as c:

            c.execute("BEGIN IMMEDIATE")

            init_tables(c)

            allowed = rate_allowed(

                c,

                "request_email",

                email_key,

                3,

                now,

                COOLDOWN

            )


            if not allowed:

                c.commit()

                return page(

                    "email",

                    "Please wait before requesting another code."

                ), 429


            # Customer recovery only
            user = c.execute("""

                SELECT id, email

                FROM users

                WHERE LOWER(email) = ?

                AND active = 1

                AND email_verified = 1

                AND role = 'customer'

            """, (email,)).fetchone()


            if user:

                user_id = user["id"]


            # Remove expired challenges

            c.execute("""

                DELETE FROM password_reset_challenges

                WHERE expires_at <= ?

            """, (now,))


            c.execute("""

                INSERT INTO password_reset_challenges (

                    id,
                    user_id,
                    email_key,
                    otp_hash,
                    expires_at

                )

                VALUES (?, ?, ?, ?, ?)

            """, (

                challenge_id,

                user_id,

                email_key,

                hash_otp(challenge_id, otp),

                now + OTP_EXPIRY

            ))

            c.commit()


        session["password_reset_id"] = challenge_id


        if user_id is not None:

            try:

                send_email_otp(
                    user["email"],
                    otp
                )

            except Exception:

                app.logger.warning(
                    "Password reset email delivery failed."
                )

                with db() as c:

                    c.execute("""

                        DELETE FROM password_reset_challenges

                        WHERE id = ?

                    """, (challenge_id,))

                    c.commit()


        return redirect(
            url_for("reset_password")
        )


    @app.route(
        "/reset-password",
        methods=["GET", "POST"]
    )
    def reset_password():

        challenge_id = session.get(
            "password_reset_id"
        )


        if not challenge_id:

            return redirect(
                url_for("forgot_password")
            )


        if request.method == "GET":

            return page(

                "reset",

                "If your account is eligible, "
                "a verification code has been sent."

            )


        otp = request.form.get(
            "otp", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        confirm = request.form.get(
            "confirm_password", ""
        )


        if not 10 <= len(password) <= 128:

            return page(

                "reset",

                "Password must contain 10 to 128 characters."

            ), 400


        if password != confirm:

            return page(

                "reset",

                "Passwords do not match."

            ), 400


        now = int(time.time())

        ip_key = identity_key(
            request.remote_addr or "unknown"
        )


        with db() as c:

            c.execute("BEGIN IMMEDIATE")

            init_tables(c)


            if not rate_allowed(
                c, "verify_ip", ip_key, 30, now
            ):

                c.commit()

                return page(

                    "reset",

                    "Too many attempts. Try again later."

                ), 429


            challenge = c.execute("""

                SELECT *

                FROM password_reset_challenges

                WHERE id = ?

            """, (challenge_id,)).fetchone()


            if (
                challenge is None
                or challenge["expires_at"] <= now
                or challenge["attempts"] >= MAX_ATTEMPTS
            ):

                c.commit()

                session.pop(
                    "password_reset_id", None
                )

                return page(

                    "email",

                    "Code expired or unavailable. Request a new code."

                ), 400


            c.execute("""

                UPDATE password_reset_challenges

                SET attempts = attempts + 1

                WHERE id = ?

            """, (challenge_id,))


            valid = (

                re.fullmatch(r"\d{6}", otp)

                and verify_otp(

                    challenge_id,

                    otp,

                    challenge["otp_hash"]

                )

                and challenge["user_id"] is not None

            )


            if not valid:

                c.commit()

                return page(

                    "reset",

                    "Invalid or expired verification code."

                ), 400


            user_id = challenge["user_id"]


            result = c.execute("""

                UPDATE users

                SET password_hash = ?

                WHERE id = ?

                AND active = 1

                AND email_verified = 1

                AND role = 'customer'

            """, (

                generate_password_hash(password),

                user_id

            ))


            if result.rowcount != 1:

                c.commit()

                return page(

                    "reset",

                    "Unable to reset password."

                ), 400


            # Invalidate all existing login sessions

            c.execute("""

                DELETE FROM auth_sessions

                WHERE user_id = ?

            """, (user_id,))


            # Remove outstanding login OTP challenges

            c.execute("""

                DELETE FROM otp_challenges

                WHERE user_id = ?

            """, (user_id,))


            # Invalidate remaining reset challenges

            c.execute("""

                DELETE FROM password_reset_challenges

                WHERE user_id = ?

            """, (user_id,))


            c.commit()


        session.clear()


        return page(

            "success",

            "Password changed successfully. "
            "Sign in using your new password.",

            True

        )