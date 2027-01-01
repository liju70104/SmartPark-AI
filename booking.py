import re
import sqlite3
import time
import secrets
from booking_email import notify_booking_event

from flask import (
    g, request, render_template,
    redirect, url_for, flash, abort
)


def install_booking(app, db):

    # CREATE BOOKING DATABASE

    with db() as c:

        c.executescript("""
            CREATE TABLE IF NOT EXISTS local_bookings (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                reference TEXT UNIQUE NOT NULL,

                user_id INTEGER NOT NULL,

                location_id INTEGER NOT NULL,

                slot_id INTEGER NOT NULL,

                vehicle_number TEXT NOT NULL,

                duration_hours INTEGER NOT NULL,

                hourly_rate INTEGER NOT NULL,

                estimated_amount INTEGER NOT NULL,

                status TEXT NOT NULL DEFAULT 'reserved'
                    CHECK(status IN ('reserved', 'cancelled', 'checked_in', 'completed')),

                entry_at INTEGER,
                exit_at INTEGER,

                created_at INTEGER NOT NULL,

                FOREIGN KEY(user_id) REFERENCES users(id),

                FOREIGN KEY(location_id)
                    REFERENCES managed_locations(id),

                FOREIGN KEY(slot_id)
                    REFERENCES managed_slots(id)

            );

            CREATE UNIQUE INDEX IF NOT EXISTS
            unique_reserved_slot
            ON local_bookings(slot_id)
            WHERE status = 'reserved';

            CREATE UNIQUE INDEX IF NOT EXISTS
            unique_reserved_vehicle
            ON local_bookings(vehicle_number)
            WHERE status = 'reserved';


            CREATE TRIGGER IF NOT EXISTS
            protect_reserved_booking_slot

            BEFORE UPDATE OF status ON managed_slots

            WHEN NEW.status != 'reserved'
            AND EXISTS (
                SELECT 1
                FROM local_bookings
                WHERE slot_id = OLD.id
                AND status = 'reserved'
            )

            BEGIN

                SELECT RAISE(
                    ABORT,
                    'Slot has an active booking'
                );

            END;

        """)


    # BOOKING PAGE

    @app.get("/bookings")
    def bookings_home():

        if g.user["role"] not in ("customer", "operator"):
            abort(403)

        with db() as c:

            slots = c.execute("""

                SELECT

                    s.id,
                    s.label,
                    s.vehicle_type,
                    s.status,

                    l.name AS location_name,
                    l.address,
                    l.hourly_rate

                FROM managed_slots s

                JOIN managed_locations l
                    ON l.id = s.location_id

                WHERE l.active = 1

                ORDER BY l.name, s.label

            """).fetchall()


            bookings = c.execute("""

                SELECT

                    b.*,

                    l.name AS location_name,

                    

                    s.label AS slot_label,

                    billing.id AS billing_session_id,

                    billing.amount AS final_amount,

                    
                    billing.status AS payment_status,

                    expiry.expired_at AS expired_at,




                    datetime(
                        b.created_at,
                        'unixepoch',
                        '+5 hours',
                        '+30 minutes'
                    ) AS booking_date

                FROM local_bookings b

                JOIN managed_locations l
                    ON l.id = b.location_id

                JOIN managed_slots s
                    ON s.id = b.slot_id

                

                LEFT JOIN sessions billing
                    
                    ON billing.booking_id = b.id

                LEFT JOIN booking_expiry_log expiry

                    ON expiry.booking_id = b.id


                WHERE b.user_id = ?



                ORDER BY b.id DESC

            """, (g.user["id"],)).fetchall()


        return render_template(

            "bookings.html",

            slots=slots,

            
            bookings=bookings,

            server_time=int(time.time()),

            booking_grace_seconds=900,


            available_count=sum(
                s["status"] == "available"
                for s in slots
            )

        )


    # CREATE BOOKING

    @app.post("/bookings/create")
    def create_booking():

        if g.user["role"] not in ("customer", "operator"):
            abort(403)

        vehicle = request.form.get(
            "vehicle_number", ""
        ).strip().upper()

        vehicle = re.sub(r"[\s-]", "", vehicle)

        if not re.fullmatch(r"[A-Z0-9]{6,15}", vehicle):

            flash("Enter a valid vehicle number.")

            return redirect(url_for("bookings_home"))


        try:

            slot_id = int(request.form["slot_id"])

            duration = int(request.form["duration"])

        except (ValueError, KeyError):

            flash("Invalid booking details.")

            return redirect(url_for("bookings_home"))


        if duration < 1 or duration > 24:

            flash("Select duration between 1 and 24 hours.")

            return redirect(url_for("bookings_home"))


        try:

            with db() as c:

                c.execute("BEGIN IMMEDIATE")

                slot = c.execute("""

                    SELECT

                        s.id,
                        s.location_id,
                        s.status,
                        l.hourly_rate

                    FROM managed_slots s

                    JOIN managed_locations l
                        ON l.id = s.location_id

                    WHERE s.id = ?
                    AND l.active = 1

                """, (slot_id,)).fetchone()


                if not slot or slot["status"] != "available":

                    flash("Selected slot is not available.")

                    return redirect(url_for("bookings_home"))


                duplicate = c.execute("""

                    SELECT id
                    FROM local_bookings

                    WHERE vehicle_number = ?
                    AND status = 'reserved'

                """, (vehicle,)).fetchone()


                if duplicate:

                    flash("This vehicle already has a reservation.")

                    return redirect(url_for("bookings_home"))


                rate = slot["hourly_rate"]

                estimated_amount = rate * duration

                reference = "SP-" + secrets.token_hex(8).upper()


                c.execute("""

                    UPDATE managed_slots

                    SET status = 'reserved'

                    WHERE id = ?
                    AND status = 'available'

                """, (slot_id,))


                c.execute("""

                    INSERT INTO local_bookings (

                        reference,
                        user_id,
                        location_id,
                        slot_id,
                        vehicle_number,
                        duration_hours,
                        hourly_rate,
                        estimated_amount,
                        status,
                        created_at

                    )

                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

                """, (

                    reference,
                    g.user["id"],
                    slot["location_id"],
                    slot_id,
                    vehicle,
                    duration,
                    rate,
                    estimated_amount,
                    "reserved",
                    int(time.time())

                ))


        except sqlite3.IntegrityError:

            flash("Booking conflict. Please select another slot.")

            return redirect(url_for("bookings_home"))


        notify_booking_event(
            db,
            g.user["id"],
            reference,
            "reserved"
        )

        flash("Booking successful: " + reference)

        return redirect(url_for("bookings_home"))


    # CANCEL BOOKING

    @app.post("/bookings/<int:booking_id>/cancel")
    def cancel_booking(booking_id):

        if g.user["role"] not in ("customer", "operator"):
            abort(403)

        with db() as c:

            c.execute("BEGIN IMMEDIATE")

            booking = c.execute("""

                SELECT *

                FROM local_bookings

                WHERE id = ?
                AND user_id = ?
                AND status = 'reserved'

            """, (

                booking_id,
                g.user["id"]

            )).fetchone()


            if not booking:
                abort(404)


            c.execute("""

                UPDATE local_bookings

                SET status = 'cancelled'

                WHERE id = ?

            """, (booking_id,))


            c.execute("""

                UPDATE managed_slots

                SET status = 'available'

                WHERE id = ?
                AND status = 'reserved'

            """, (booking["slot_id"],))


        notify_booking_event(
            db,
            g.user["id"],
            booking["reference"],
            "cancelled"
        )

        flash("Booking cancelled successfully.")

        return redirect(url_for("bookings_home"))