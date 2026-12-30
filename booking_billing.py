import re

from flask import request, jsonify


def install_booking_billing(app, db):

    with db() as c:

        columns = {

            row["name"]

            for row in c.execute(
                "PRAGMA table_info(sessions)"
            )

        }

        if "booking_id" not in columns:

            c.execute("""

                ALTER TABLE sessions

                ADD COLUMN booking_id INTEGER

            """)


        c.execute("""

            CREATE UNIQUE INDEX IF NOT EXISTS
            unique_booking_session

            ON sessions(booking_id)

            WHERE booking_id IS NOT NULL

        """)


    # BLOCK MANUAL EXIT FOR QR-BASED SESSIONS

    @app.before_request
    def protect_booking_billing():

        if request.method != "POST":
            return

        match = re.fullmatch(

            r"/api/sessions/(\d+)/bill",

            request.path

        )

        if not match:
            return

        with db() as c:

            record = c.execute("""

                SELECT booking_id

                FROM sessions

                WHERE id = ?

            """, (int(match.group(1)),)).fetchone()


        if record and record["booking_id"] is not None:

            return jsonify({

                "error":
                    "QR booking must be completed through Admin Gate Control."

            }), 409


# CREATE SESSION DURING VERIFIED ENTRY

def start_booking_session(c, booking, entry_time):

    existing = c.execute("""

        SELECT id

        FROM sessions

        WHERE REPLACE(
            REPLACE(UPPER(vehicle), ' ', ''),
            '-', ''
        ) = ?

        AND status = 'active'

    """, (booking["vehicle_number"],)).fetchone()


    if existing:
        return False


    linked = c.execute("""

        SELECT id

        FROM sessions

        WHERE booking_id = ?

    """, (booking["id"],)).fetchone()


    if linked:
        return False


    location = c.execute("""

        SELECT name, address, osm_url

        FROM managed_locations

        WHERE id = ?

    """, (booking["location_id"],)).fetchone()


    slot = c.execute("""

        SELECT vehicle_type

        FROM managed_slots

        WHERE id = ?

    """, (booking["slot_id"],)).fetchone()


    if not location or not slot:
        return False


    c.execute("""

        INSERT INTO sessions (

            place,

            address,

            vehicle,

            vehicle_type,

            rate,

            start,

            status,

            osm_url,

            user_id,

            booking_id

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

    """, (

        location["name"],

        location["address"],

        booking["vehicle_number"],

        slot["vehicle_type"],

        booking["hourly_rate"],

        entry_time,

        "active",

        location["osm_url"] or "",

        booking["user_id"],

        booking["id"]

    ))

    return True


# GENERATE FINAL BILL DURING VERIFIED EXIT

def finish_booking_session(c, booking, exit_time):

    entry_time = booking["entry_at"]

    if entry_time is None or exit_time < entry_time:
        return False


    session = c.execute("""

        SELECT *

        FROM sessions

        WHERE booking_id = ?

    """, (booking["id"],)).fetchone()


    # SUPPORT BOOKINGS CHECKED IN BEFORE THIS UPGRADE

    if not session:

        overlap = c.execute("""

            SELECT id

            FROM sessions

            WHERE REPLACE(
                REPLACE(UPPER(vehicle), ' ', ''),
                '-', ''
            ) = ?

            AND start <= ?

            AND COALESCE(finish, ?) >= ?

        """, (

            booking["vehicle_number"],

            exit_time,

            exit_time,

            entry_time

        )).fetchone()


        if overlap:
            return False


        if not start_booking_session(
            c, booking, entry_time
        ):

            return False


        session = c.execute("""

            SELECT *

            FROM sessions

            WHERE booking_id = ?

        """, (booking["id"],)).fetchone()


    if session["status"] != "active":
        return False


    seconds = exit_time - entry_time

    hours = max(

        1,

        (seconds + 3599) // 3600

    )

    amount = hours * booking["hourly_rate"]


    c.execute("""

        UPDATE sessions

        SET

            finish = ?,

            amount = ?,

            status = 'unpaid'

        WHERE id = ?

    """, (

        exit_time,

        amount,

        session["id"]

    ))

    return True