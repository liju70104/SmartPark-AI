import time
import sqlite3

from flask import request, abort


GRACE_PERIOD_MINUTES = 15
GRACE_PERIOD_SECONDS = GRACE_PERIOD_MINUTES * 60


def expire_bookings(c, now=None, in_transaction=False):

    if not in_transaction:
        c.execute("BEGIN IMMEDIATE")

    elif not c.in_transaction:
        raise RuntimeError("Active transaction required.")

    now = int(time.time()) if now is None else int(now)

    cutoff = now - GRACE_PERIOD_SECONDS

    # Maintain a separate expiry history
    c.execute("""
        CREATE TABLE IF NOT EXISTS booking_expiry_log (

            booking_id INTEGER PRIMARY KEY,

            deadline_at INTEGER NOT NULL,

            expired_at INTEGER NOT NULL,

            reason TEXT NOT NULL,

            FOREIGN KEY(booking_id)
                REFERENCES local_bookings(id)

        )
    """)

    # Find overdue reservations
    bookings = c.execute("""
        SELECT id, slot_id, created_at

        FROM local_bookings

        WHERE status = 'reserved'

        AND created_at <= ?

    """, (cutoff,)).fetchall()

    expired_count = 0

    for booking in bookings:

        booking_id = booking[0]
        slot_id = booking[1]
        created_at = booking[2]

        # Change only a currently reserved booking
        result = c.execute("""
            UPDATE local_bookings

            SET status = 'cancelled'

            WHERE id = ?

            AND status = 'reserved'

        """, (booking_id,))

        if result.rowcount != 1:
            continue

        # Record the actual expiry reason
        c.execute("""
            INSERT INTO booking_expiry_log (

                booking_id,
                deadline_at,
                expired_at,
                reason

            )

            VALUES (?, ?, ?, ?)

        """, (

            booking_id,

            created_at + GRACE_PERIOD_SECONDS,

            now,

            "Check-in grace period exceeded"

        ))

        # Release slot only if no active booking uses it
        c.execute("""
            UPDATE managed_slots

            SET status = 'available'

            WHERE id = ?

            AND status = 'reserved'

            AND NOT EXISTS (

                SELECT 1

                FROM local_bookings

                WHERE slot_id = ?

                AND status IN (
                    'reserved',
                    'checked_in'
                )

            )

        """, (slot_id, slot_id))

        expired_count += 1

    return expired_count


def install_booking_expiry(app, db):

    def run_expiry():

        with db() as c:

            count = expire_bookings(c)

            c.commit()

            return count

    @app.before_request
    def automatic_booking_expiry():

        # Do not process static assets
        if request.endpoint == "static":
            return

        relevant_paths = (

            "/bookings",
            "/admin/gate",
            "/admin/parking",
            "/recommendations",
            "/parking-catalog",
            "/api/parking",
            "/api/parking-layout",
            "/notifications"

        )

        if (
            request.path != "/"
            and not request.path.startswith(relevant_paths)
        ):
            return

        try:

            count = run_expiry()

            if count:

                app.logger.info(
                    "%s overdue bookings expired.",
                    count
                )

        except sqlite3.Error:

            app.logger.exception(
                "Booking expiry processing failed."
            )

            abort(
                503,
                description="Parking inventory temporarily unavailable."
            )

    @app.cli.command("expire-bookings")
    def expire_bookings_command():

        count = run_expiry()

        print(f"Expired bookings: {count}")


    print("SmartPark booking expiry engine enabled.")