# ==========================================
# SMARTPARK 5.0 - ADMIN MANAGEMENT PANEL
# ==========================================

import time

from functools import wraps

from flask import (
    g,
    request,
    render_template,
    redirect,
    url_for,
    abort,
    flash
)


def install_admin(app, db):


    # ==========================================
    # ADMIN AUTHORIZATION
    # ==========================================

    def admin_required(function):

        @wraps(function)
        def protected(*args, **kwargs):

            if not g.user:

                return redirect(
                    url_for("admin_login")
                )

            if g.user["role"] != "admin":

                abort(403)

            return function(*args, **kwargs)

        return protected


    # ==========================================
    # ADMIN DASHBOARD
    # ==========================================

    @app.get("/admin/dashboard")
    @admin_required
    def admin_dashboard():

        search = request.args.get(
            "q", ""
        ).strip()[:100]

        with db() as c:


            # USER STATISTICS

            stats = c.execute("""
                SELECT

                    COUNT(*) AS total_users,

                    COALESCE(
                        SUM(CASE WHEN active = 1
                        THEN 1 ELSE 0 END), 0
                    ) AS active_users,

                    COALESCE(
                        SUM(CASE WHEN active = 0
                        THEN 1 ELSE 0 END), 0
                    ) AS disabled_users,

                    COALESCE(
                        SUM(CASE WHEN role = 'operator'
                        THEN 1 ELSE 0 END), 0
                    ) AS operators,

                    COALESCE(
                        SUM(CASE WHEN role = 'customer'
                        THEN 1 ELSE 0 END), 0
                    ) AS customers

                FROM users

            """).fetchone()


            # USER RECORDS

            users = c.execute("""
                SELECT

                    id,
                    name,
                    email,
                    role,
                    active,
                    email_verified,
                    created_at,
                    last_login

                FROM users

                WHERE name LIKE ?

                OR email LIKE ?

                ORDER BY id DESC

            """, (

                f"%{search}%",

                f"%{search}%"

            )).fetchall()


            # PARKING STATISTICS

            parking = c.execute("""
                SELECT

                    COUNT(*) AS total_sessions,

                    COALESCE(
                        SUM(CASE WHEN status = 'active'
                        THEN 1 ELSE 0 END), 0
                    ) AS active_sessions

                FROM sessions

            """).fetchone()


            # SECURITY AUDIT LOGS

            logs = c.execute("""
                SELECT

                    security_events.id,

                    security_events.event,

                    security_events.created_at,

                    users.name,

                    users.email

                FROM security_events

                LEFT JOIN users
                    ON users.id = security_events.user_id

                ORDER BY security_events.id DESC

                LIMIT 50

            """).fetchall()

        return render_template(

            "admin.html",

            stats=stats,

            users=users,

            parking=parking,

            logs=logs,

            search=search

        )


    # ==========================================
    # UPDATE USER ROLE AND ACCOUNT STATUS
    # ==========================================

    @app.post("/admin/users/<int:user_id>/update")
    @admin_required
    def admin_update_user(user_id):

        new_role = request.form.get(
            "role", ""
        )

        active_value = request.form.get(
            "active", ""
        )


        # ADMIN ACCOUNT PROTECTION

        if user_id == g.user["id"]:

            flash(
                "You cannot modify your own admin role.",
                "error"
            )

            return redirect(
                url_for("admin_dashboard")
            )


        # ONLY CUSTOMER AND OPERATOR ROLES
        # CAN BE ASSIGNED THROUGH THIS PAGE

        if new_role not in (
            "customer", "operator"
        ):

            abort(400)

        if active_value not in ("0", "1"):

            abort(400)

        active = int(active_value)

        with db() as c:

            c.execute("BEGIN IMMEDIATE")

            target = c.execute("""
                SELECT id, role, active

                FROM users

                WHERE id = ?

            """, (user_id,)).fetchone()

            if not target:

                abort(404)

            if target["role"] == "admin":

                flash(
                    "Administrator accounts are protected.",
                    "error"
                )

                return redirect(
                    url_for("admin_dashboard")
                )

            if (
                target["role"] != new_role

                or target["active"] != active
            ):

                c.execute("""
                    UPDATE users

                    SET role = ?,

                        active = ?

                    WHERE id = ?

                """, (

                    new_role,

                    active,

                    user_id

                ))


                # REVOKE EXISTING LOGIN SESSIONS

                c.execute("""
                    DELETE FROM auth_sessions

                    WHERE user_id = ?

                """, (user_id,))


                # INVALIDATE PENDING OTP REQUESTS

                c.execute("""
                    DELETE FROM otp_challenges

                    WHERE user_id = ?

                """, (user_id,))


                # SECURITY AUDIT LOG

                c.execute("""
                    INSERT INTO security_events (

                        event,

                        user_id,

                        created_at

                    )

                    VALUES (?, ?, ?)

                """, (

                    f"User {user_id}: "
                    f"role={new_role}, active={active}",

                    g.user["id"],

                    int(time.time())

                ))

        flash(

            "User account updated successfully.",

            "success"

        )

        return redirect(
            url_for("admin_dashboard")
        )