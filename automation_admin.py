import time

from datetime import datetime, timezone, timedelta

from flask import g, abort, render_template

from booking_expiry import GRACE_PERIOD_SECONDS


IST = timezone(timedelta(hours=5, minutes=30))


def format_time(value):

    if value is None:
        return "Not recorded"

    return datetime.fromtimestamp(
        value,
        tz=IST
    ).strftime("%d %b %Y, %I:%M:%S %p")


def table_exists(c, name):

    return c.execute("""

        SELECT 1 FROM sqlite_master

        WHERE type = 'table'

        AND name = ?

    """, (name,)).fetchone() is not None


def install_automation_admin(app, db):

    @app.get("/admin/automation")
    def automation_admin():

        user = getattr(g, "user", None)

        if user is None or user["role"] != "admin":

            abort(403)


        now = int(time.time())

        today_start = int(
            datetime.now(IST).replace(
                hour=0,
                minute=0,
                second=0,
                microsecond=0
            ).timestamp()
        )


        worker_state = None

        total_expired = 0

        today_expired = 0

        logs = []


        with db() as c:

            if table_exists(
                c, "automation_worker_state"
            ):

                worker_state = c.execute("""

                    SELECT *

                    FROM automation_worker_state

                    WHERE id = 1

                """).fetchone()


            if table_exists(
                c, "booking_expiry_log"
            ):

                total_expired = c.execute("""

                    SELECT COUNT(*)

                    FROM booking_expiry_log

                """).fetchone()[0]


                today_expired = c.execute("""

                    SELECT COUNT(*)

                    FROM booking_expiry_log

                    WHERE expired_at >= ?

                """, (today_start,)).fetchone()[0]


                logs = c.execute("""

                    SELECT

                        e.booking_id,

                        e.expired_at,

                        e.deadline_at,

                        e.reason,

                        l.name AS location,

                        s.label AS slot

                    FROM booking_expiry_log e

                    JOIN local_bookings b
                        ON b.id = e.booking_id

                    LEFT JOIN managed_locations l
                        ON l.id = b.location_id

                    LEFT JOIN managed_slots s
                        ON s.id = b.slot_id

                    ORDER BY e.expired_at DESC

                    LIMIT 20

                """).fetchall()


            pending = c.execute("""

                SELECT COUNT(*)

                FROM local_bookings

                WHERE status = 'reserved'

                AND created_at <= ?

            """, (
                now - GRACE_PERIOD_SECONDS,
            )).fetchone()[0]


        status = "Not Started"

        status_class = "neutral"

        heartbeat_age = None

        scans = 0

        last_count = 0

        last_heartbeat = "Not recorded"


        if worker_state:

            heartbeat_age = (
                now - worker_state["last_heartbeat"]
            )

            scans = worker_state["successful_scans"]

            last_count = worker_state["last_expired_count"]

            last_heartbeat = format_time(
                worker_state["last_heartbeat"]
            )


            if worker_state["status"] == "stopped":

                status = "Stopped"

                status_class = "danger"


            elif 0 <= heartbeat_age <= 35:

                status = "Active"

                status_class = "success"


            else:

                status = "Heartbeat Stale"

                status_class = "warning"


        history = [

            {

                "id": row["booking_id"],

                "location": row["location"]
                    or "Location unavailable",

                "slot": row["slot"]
                    or "Slot unavailable",

                "deadline": format_time(
                    row["deadline_at"]
                ),

                "expired_at": format_time(
                    row["expired_at"]
                ),

                "reason": row["reason"]

            }

            for row in logs

        ]


        response = app.make_response(

            render_template(

                "automation_admin.html",

                status=status,

                status_class=status_class,

                heartbeat_age=heartbeat_age,

                last_heartbeat=last_heartbeat,

                scans=scans,

                last_count=last_count,

                total_expired=total_expired,

                today_expired=today_expired,

                pending=pending,

                grace_minutes=GRACE_PERIOD_SECONDS // 60,

                history=history

            )

        )

        response.headers["Cache-Control"] = "no-store"

        return response