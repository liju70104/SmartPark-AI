# ==========================================
# SMARTPARK 5.0 - AUTHENTICATION AND RBAC
# ==========================================

import os
import re
import time
import hmac
import secrets
import hashlib

from pathlib import Path
from getpass import getpass
from functools import wraps

from flask import (
    session,
    g,
    request,
    jsonify,
    redirect,
    url_for,
    render_template,
    abort
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from security import (
    generate_otp,
    hash_otp,
    verify_otp,
    verify_captcha,
    send_email_otp
)


OTP_EXPIRY = 300
MAX_OTP_ATTEMPTS = 5
RESEND_COOLDOWN = 60
SESSION_EXPIRY = 8 * 60 * 60


# ==========================================
# INSTALL AUTHENTICATION
# ==========================================

def install_auth(app, db):

    # SECRET KEY

    key_file = Path(app.root_path) / ".smartpark-key"

    if os.getenv("DATABASE_URL") and not os.getenv("SMARTPARK_SECRET_KEY"):
        raise RuntimeError("SMARTPARK_SECRET_KEY must be configured for cloud use.")

    if not os.getenv("SMARTPARK_SECRET_KEY"):

        try:

            with key_file.open("x") as f:

                f.write(secrets.token_hex(32))

            if os.name != "nt":

                key_file.chmod(0o600)

        except FileExistsError:

            pass

    app.secret_key = (
        os.getenv("SMARTPARK_SECRET_KEY")
        or key_file.read_text().strip()
    )

    app.config.update(

        SESSION_COOKIE_HTTPONLY=True,

        SESSION_COOKIE_SAMESITE="Lax",

        SESSION_COOKIE_SECURE=(
            os.getenv("SMARTPARK_HTTPS") == "1"
        ),

        MAX_CONTENT_LENGTH=65536

    )


    # ==========================================
    # DATABASE MIGRATION
    # ==========================================

    with db() as c:

        c.execute("""
            CREATE TABLE IF NOT EXISTS users (

                id INTEGER PRIMARY KEY,

                name TEXT NOT NULL,

                email TEXT NOT NULL
                    UNIQUE COLLATE NOCASE,

                password_hash TEXT NOT NULL,

                role TEXT NOT NULL
                    DEFAULT 'customer'

            )
        """)

        columns = {

            row["name"]

            for row in c.execute(
                "PRAGMA table_info(users)"
            )

        }

        additions = {

            "active":
                "INTEGER NOT NULL DEFAULT 1",

            "email_verified":
                "INTEGER NOT NULL DEFAULT 0",

            "last_login":
                "INTEGER",

            "created_at":
                "INTEGER"

        }

        for name, definition in additions.items():

            if name not in columns:

                c.execute(
                    f"ALTER TABLE users "
                    f"ADD COLUMN {name} {definition}"
                )

        session_columns = {

            row["name"]

            for row in c.execute(
                "PRAGMA table_info(sessions)"
            )

        }

        if "user_id" not in session_columns:

            c.execute("""
                ALTER TABLE sessions
                ADD COLUMN user_id INTEGER
                REFERENCES users(id)
            """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS otp_challenges (

                id TEXT PRIMARY KEY,

                user_id INTEGER,

                name TEXT,

                email TEXT NOT NULL,

                password_hash TEXT,

                purpose TEXT NOT NULL,

                otp_hash TEXT NOT NULL,

                expires_at INTEGER NOT NULL,

                sent_at INTEGER NOT NULL,

                attempts INTEGER NOT NULL DEFAULT 0

            )
        """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS auth_sessions (

                token_hash TEXT PRIMARY KEY,

                user_id INTEGER NOT NULL,

                expires_at INTEGER NOT NULL,

                FOREIGN KEY(user_id)
                    REFERENCES users(id)

            )
        """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS security_events (

                id INTEGER PRIMARY KEY,

                event TEXT NOT NULL,

                user_id INTEGER,

                created_at INTEGER NOT NULL

            )
        """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS rate_events (

                bucket TEXT NOT NULL,

                created_at INTEGER NOT NULL

            )
        """)

        c.execute("""
            CREATE INDEX IF NOT EXISTS rate_events_idx
            ON rate_events(bucket, created_at)
        """)


    # ==========================================
    # CSRF PROTECTION
    # ==========================================

    def csrf():

        if "csrf" not in session:

            session["csrf"] = secrets.token_hex(24)

        return session["csrf"]


    app.jinja_env.globals["csrf_token"] = csrf


    # ==========================================
    # SECURITY EVENT LOGGER
    # ==========================================

    def audit(event, user_id=None):

        with db() as c:

            c.execute("""
                INSERT INTO security_events (
                    event,
                    user_id,
                    created_at
                )

                VALUES (?, ?, ?)
            """, (

                event,

                user_id,

                int(time.time())

            ))


    # ==========================================
    # SESSION TOKEN HASHING
    # ==========================================

    def token_hash(token):

        return hashlib.sha256(
            token.encode("utf-8")
        ).hexdigest()


    # ==========================================
    # RATE LIMITING
    # ==========================================

    def rate_allowed(scope, identifier, limit, window):

        bucket = token_hash(
            scope + ":" + identifier
        )

        now = int(time.time())

        with db() as c:

            c.execute("BEGIN IMMEDIATE")

            c.execute("""
                DELETE FROM rate_events
                WHERE created_at < ?
            """, (now - 86400,))

            count = c.execute("""
                SELECT COUNT(*) AS total
                FROM rate_events

                WHERE bucket = ?
                AND created_at > ?
            """, (

                bucket,

                now - window

            )).fetchone()["total"]

            if count >= limit:

                return False

            c.execute("""
                INSERT INTO rate_events (
                    bucket,
                    created_at
                )

                VALUES (?, ?)
            """, (bucket, now))

        return True


    def client_ip():

        return request.remote_addr or "unknown"


    # ==========================================
    # EMAIL VALIDATION
    # ==========================================

    def valid_email(email):

        return (

            len(email) <= 254

            and re.fullmatch(
                r"[^\s@]+@[^\s@]+\.[^\s@]+",
                email
            ) is not None

        )


    # ==========================================
    # AUTHENTICATION PAGE
    # ==========================================

    def auth_page(mode, error=""):

        return render_template(

            "auth.html",

            mode=mode,

            error=error,

            site_key=os.getenv(
                "TURNSTILE_SITE_KEY", ""
            )

        )


    # ==========================================
    # REQUEST PROTECTION
    # ==========================================

    @app.before_request
    def protect():

        g.user = None

        if request.endpoint == "static":

            return

        token = session.get("auth_token")

        if token:

            with db() as c:

                g.user = c.execute("""
                    SELECT
                        users.id,
                        users.name,
                        users.email,
                        users.role,
                        users.active,
                        users.email_verified

                    FROM auth_sessions

                    JOIN users
                    ON users.id = auth_sessions.user_id

                    WHERE auth_sessions.token_hash = ?

                    AND auth_sessions.expires_at > ?

                    AND users.active = 1

                    AND users.email_verified = 1

                """, (

                    token_hash(token),

                    int(time.time())

                )).fetchone()

        if request.method in (
            "POST", "PUT", "PATCH", "DELETE"
        ):

            supplied = (

                request.headers.get("X-CSRF-Token")

                or request.form.get(
                    "csrf_token", ""
                )

            )

            if not hmac.compare_digest(
                csrf(),
                supplied
            ):

                if request.path.startswith("/api/"):

                    return jsonify(
                        error="Invalid security token"
                    ), 403

                abort(403)

        public_pages = (

            "login",

            "admin_login",

            "register_account",

            "otp_page",

            "resend_otp",
            "forgot_password",
            "reset_password"

        )

        if request.endpoint in public_pages:

            return

        if not g.user:

            if request.path.startswith("/api/"):

                return jsonify(
                    error="Authentication required"
                ), 401

            return redirect(url_for("login"))

        # ADMIN ROUTE PROTECTION

        if (

            request.path.startswith("/admin/")

            or request.path.startswith("/api/admin/")

        ):

            if g.user["role"] != "admin":

                if request.path.startswith("/api/"):

                    return jsonify(
                        error="Access denied"
                    ), 403

                abort(403)

        # CUSTOMER SESSION ISOLATION

        if (

            request.path.startswith("/api/sessions/")

            and g.user["role"] != "admin"

        ):

            sid = (request.view_args or {}).get("i")

            with db() as c:

                allowed = c.execute("""
                    SELECT id

                    FROM sessions

                    WHERE id = ?
                    AND user_id = ?
                """, (

                    sid,

                    g.user["id"]

                )).fetchone()

            if not allowed:

                return jsonify(
                    error="Session not found"
                ), 404


    # ==========================================
    # CREATE OTP CHALLENGE
    # ==========================================

    def start_challenge(

        email,

        purpose,

        user_id=None,

        name=None,

        password_hash=None,

        replace_id=None

    ):

        if not rate_allowed(
            "otp_email", email, 5, 3600
        ):

            raise RuntimeError(
                "Too many OTP requests. Try again later."
            )

        if not rate_allowed(
            "otp_ip", client_ip(), 15, 3600
        ):

            raise RuntimeError(
                "Too many OTP requests. Try again later."
            )

        challenge_id = secrets.token_hex(32)

        otp = generate_otp()

        now = int(time.time())

        with db() as c:

            c.execute("""
                DELETE FROM otp_challenges
                WHERE expires_at <= ?
            """, (now,))

            if replace_id:

                removed = c.execute("""
                    DELETE FROM otp_challenges

                    WHERE id = ?
                    AND sent_at <= ?
                """, (

                    replace_id,

                    now - RESEND_COOLDOWN

                ))

                if removed.rowcount != 1:

                    raise RuntimeError(
                        "This challenge cannot be resent."
                    )

            elif session.get("pending_otp"):

                c.execute("""
                    DELETE FROM otp_challenges
                    WHERE id = ?
                """, (

                    session["pending_otp"],

                ))

            c.execute("""
                INSERT INTO otp_challenges (

                    id,
                    user_id,
                    name,
                    email,
                    password_hash,
                    purpose,
                    otp_hash,
                    expires_at,
                    sent_at

                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

            """, (

                challenge_id,

                user_id,

                name,

                email,

                password_hash,

                purpose,

                hash_otp(challenge_id, otp),

                now + OTP_EXPIRY,

                now

            ))

        try:

            send_email_otp(email, otp)

        except Exception:

            with db() as c:

                c.execute("""
                    DELETE FROM otp_challenges
                    WHERE id = ?
                """, (challenge_id,))

            raise RuntimeError(
                "Email delivery failed. Try again later."
            )

        session["pending_otp"] = challenge_id

        audit("otp_sent", user_id)


    # ==========================================
    # LOGIN AND CAPTCHA
    # ==========================================

    def sign_in(admin=False):

        mode = "admin" if admin else "login"

        if request.method == "GET":

            return auth_page(mode)

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        captcha = request.form.get(
            "cf-turnstile-response", ""
        )

        if not rate_allowed(
            "login_ip", client_ip(), 30, 900
        ):

            return auth_page(
                mode,
                "Too many attempts. Try again later."
            ), 429

        if not verify_captcha(captcha):

            return auth_page(
                mode,
                "CAPTCHA verification failed."
            ), 400

        if not valid_email(email):

            return auth_page(
                mode,
                "Invalid login details."
            ), 400

        if not rate_allowed(
            "login_email", email, 10, 900
        ):

            return auth_page(
                mode,
                "Too many login attempts."
            ), 429

        if not 1 <= len(password) <= 128:

            return auth_page(
                mode,
                "Invalid login details."
            ), 400

        with db() as c:

            user = c.execute("""
                SELECT *
                FROM users
                WHERE email = ?
            """, (email,)).fetchone()

        roles = (

            ("admin",)

            if admin

            else ("customer", "operator")

        )

        if (

            not user

            or not user["active"]

            or user["role"] not in roles

            or not check_password_hash(

                user["password_hash"],

                password

            )

        ):

            audit("login_failed")

            return auth_page(

                mode,

                "Invalid email or password."

            ), 401

        try:

            start_challenge(

                email=email,

                purpose=(
                    "admin_login"
                    if admin
                    else "login"
                ),

                user_id=user["id"]

            )

        except RuntimeError as error:

            return auth_page(
                mode, str(error)
            ), 503

        return redirect(url_for("otp_page"))


    @app.route("/login", methods=["GET", "POST"])
    def login():

        return sign_in()


    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login():

        return sign_in(admin=True)


    # ==========================================
    # USER REGISTRATION
    # ==========================================

    @app.route("/register", methods=["GET", "POST"])
    def register_account():

        if request.method == "GET":

            return auth_page("register")

        name = request.form.get(
            "name", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        captcha = request.form.get(
            "cf-turnstile-response", ""
        )

        if not rate_allowed(
            "register_ip", client_ip(), 15, 900
        ):

            return auth_page(
                "register",
                "Too many requests."
            ), 429

        if not verify_captcha(captcha):

            return auth_page(

                "register",

                "CAPTCHA verification failed."

            ), 400

        if (

            not 1 <= len(name) <= 80

            or not valid_email(email)

            or not 10 <= len(password) <= 128

        ):

            return auth_page(

                "register",

                "Enter valid details and a password "
                "of at least 10 characters."

            ), 400

        with db() as c:

            existing = c.execute("""
                SELECT id
                FROM users
                WHERE email = ?
            """, (email,)).fetchone()

        if existing:

            return auth_page(

                "register",

                "Registration unavailable. "
                "Try signing in."

            ), 409

        try:

            start_challenge(

                email=email,

                purpose="register",

                name=name,

                password_hash=generate_password_hash(
                    password
                )

            )

        except RuntimeError as error:

            return auth_page(
                "register", str(error)
            ), 503

        return redirect(url_for("otp_page"))


    # ==========================================
    # OTP VERIFICATION PAGE
    # ==========================================

    @app.route("/verify-otp", methods=["GET", "POST"])
    def otp_page():

        challenge_id = session.get("pending_otp")

        if not challenge_id:

            return redirect(url_for("login"))

        now = int(time.time())

        if request.method == "GET":

            with db() as c:

                challenge = c.execute("""
                    SELECT *
                    FROM otp_challenges
                    WHERE id = ?
                """, (challenge_id,)).fetchone()

            if not challenge:

                return redirect(url_for("login"))

            return render_template(

                "otp.html",

                email=challenge["email"],

                expiry=max(
                    0,
                    challenge["expires_at"] - now
                ),

                cooldown=max(
                    0,
                    challenge["sent_at"]
                    + RESEND_COOLDOWN - now
                ),

                error=""

            )

        entered_otp = request.form.get(
            "otp", ""
        ).strip()

        if not rate_allowed(
            "verify_ip", client_ip(), 40, 900
        ):

            abort(429)

        with db() as c:

            c.execute("BEGIN IMMEDIATE")

            challenge = c.execute("""
                SELECT *
                FROM otp_challenges
                WHERE id = ?
            """, (challenge_id,)).fetchone()

            if not challenge:

                return redirect(url_for("login"))

            if (

                challenge["expires_at"] <= now

                or challenge["attempts"]
                >= MAX_OTP_ATTEMPTS

            ):

                c.execute("""
                    DELETE FROM otp_challenges
                    WHERE id = ?
                """, (challenge_id,))

                session.pop("pending_otp", None)

                return auth_page(

                    "login",

                    "OTP expired or attempt limit reached."

                ), 400

            if not verify_otp(

                challenge_id,

                entered_otp,

                challenge["otp_hash"]

            ):

                c.execute("""
                    UPDATE otp_challenges

                    SET attempts = attempts + 1

                    WHERE id = ?
                """, (challenge_id,))

                return render_template(

                    "otp.html",

                    email=challenge["email"],

                    expiry=max(
                        0,
                        challenge["expires_at"] - now
                    ),

                    cooldown=max(
                        0,
                        challenge["sent_at"]
                        + RESEND_COOLDOWN - now
                    ),

                    error="Incorrect OTP."

                ), 400

            # OTP SUCCESSFUL

            if challenge["purpose"] == "register":

                existing = c.execute("""
                    SELECT id
                    FROM users
                    WHERE email = ?
                """, (challenge["email"],)).fetchone()

                if existing:

                    return auth_page(
                        "login",
                        "Account already registered."
                    ), 409

                cursor = c.execute("""
                    INSERT INTO users (

                        name,
                        email,
                        password_hash,
                        role,
                        active,
                        email_verified,
                        created_at

                    )

                    VALUES (?, ?, ?, 'customer', 1, 1, ?)

                """, (

                    challenge["name"],

                    challenge["email"],

                    challenge["password_hash"],

                    now

                ))

                uid = cursor.lastrowid

            else:

                uid = challenge["user_id"]

                user = c.execute("""
                    SELECT id, role, active

                    FROM users
                    WHERE id = ?
                """, (uid,)).fetchone()

                expected_roles = (

                    ("admin",)

                    if challenge["purpose"] == "admin_login"

                    else ("customer", "operator")

                )

                if (

                    not user

                    or not user["active"]

                    or user["role"] not in expected_roles

                ):

                    return auth_page(
                        "login",
                        "Account access unavailable."
                    ), 403

            # PREVENT OTP REUSE

            c.execute("""
                DELETE FROM otp_challenges
                WHERE id = ?
            """, (challenge_id,))

            # CREATE SECURE SERVER-SIDE SESSION

            new_token = secrets.token_urlsafe(32)

            old_token = session.get("auth_token")

            if old_token:

                c.execute("""
                    DELETE FROM auth_sessions
                    WHERE token_hash = ?
                """, (token_hash(old_token),))

            c.execute("""
                INSERT INTO auth_sessions (

                    token_hash,
                    user_id,
                    expires_at

                )

                VALUES (?, ?, ?)
            """, (

                token_hash(new_token),

                uid,

                now + SESSION_EXPIRY

            ))

            c.execute("""
                UPDATE users

                SET email_verified = 1,
                    last_login = ?

                WHERE id = ?
            """, (now, uid))

        session.clear()

        session["uid"] = uid

        session["auth_token"] = new_token

        csrf()

        audit("login_success", uid)

        return redirect(
            url_for(
                "admin_dashboard"
                if challenge["purpose"] == "admin_login"
                else "home"
            )
        )


    # ==========================================
    # RESEND OTP
    # ==========================================

    @app.post("/resend-otp")
    def resend_otp():

        challenge_id = session.get("pending_otp")

        if not challenge_id:

            return redirect(url_for("login"))

        with db() as c:

            challenge = c.execute("""
                SELECT *
                FROM otp_challenges
                WHERE id = ?
            """, (challenge_id,)).fetchone()

        if not challenge:

            return redirect(url_for("login"))

        now = int(time.time())

        if (

            challenge["expires_at"] <= now

            or challenge["attempts"]
            >= MAX_OTP_ATTEMPTS

        ):

            return redirect(url_for("login"))

        if now - challenge["sent_at"] < RESEND_COOLDOWN:

            return redirect(url_for("otp_page"))

        try:

            start_challenge(

                email=challenge["email"],

                purpose=challenge["purpose"],

                user_id=challenge["user_id"],

                name=challenge["name"],

                password_hash=challenge["password_hash"],

                replace_id=challenge_id

            )

        except RuntimeError:

            return auth_page(

                "login",

                "Unable to resend OTP. "
                "Try signing in again later."

            ), 429

        return redirect(url_for("otp_page"))


    # ==========================================
    # PROFILE MANAGEMENT
    # ==========================================

    @app.post("/api/profile")
    def profile():

        data = request.get_json(silent=True) or {}

        if not isinstance(data, dict):

            return jsonify(
                error="Invalid data"
            ), 400

        name = data.get("name", "")

        if not isinstance(name, str):

            return jsonify(
                error="Invalid name"
            ), 400

        name = name.strip()

        if not 1 <= len(name) <= 80:

            return jsonify(
                error="Enter a valid display name"
            ), 400

        with db() as c:

            c.execute("""
                UPDATE users

                SET name = ?

                WHERE id = ?
            """, (name, g.user["id"]))

        audit("profile_updated", g.user["id"])

        return jsonify(

            ok=True,

            name=name

        )


    # ==========================================
    # SECURE LOGOUT
    # ==========================================

    @app.post("/logout")
    def logout():

        token = session.get("auth_token")

        uid = g.user["id"]

        if token:

            with db() as c:

                c.execute("""
                    DELETE FROM auth_sessions
                    WHERE token_hash = ?
                """, (token_hash(token),))

        session.clear()

        audit("logout", uid)

        return redirect(url_for("login"))


    # ==========================================
    # ADMIN ACCOUNT CREATION
    # ==========================================

    @app.cli.command("create-admin")
    def create_admin():

        email = input(
            "Admin email: "
        ).strip().lower()

        name = input(
            "Admin name: "
        ).strip()

        password = getpass(
            "Admin password (10+ characters): "
        )

        if (

            not valid_email(email)

            or not 1 <= len(name) <= 80

            or not 10 <= len(password) <= 128

        ):

            raise SystemExit("Invalid account details.")

        with db() as c:

            existing = c.execute("""
                SELECT id
                FROM users
                WHERE email = ?
            """, (email,)).fetchone()

            if existing:

                raise SystemExit(
                    "Email already registered. "
                    "Use a separate admin email."
                )

            c.execute("""
                INSERT INTO users (

                    name,
                    email,
                    password_hash,
                    role,
                    active,
                    email_verified,
                    created_at

                )

                VALUES (?, ?, ?, 'admin', 1, 0, ?)

            """, (

                name,

                email,

                generate_password_hash(password),

                int(time.time())

            ))

        print("Admin account created.")

        print("Email OTP verification required at login.")