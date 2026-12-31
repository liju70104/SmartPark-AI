from booking_billing import start_booking_session, finish_booking_session

import re
import time
import cv2
import numpy as np

from io import BytesIO
from PIL import Image

from flask import (
    g,
    request,
    render_template,
    redirect,
    url_for,
    flash,
    abort
)


def install_gate_control(app, db):

    # ADMIN GATE DASHBOARD

    @app.get("/admin/gate")
    def gate_dashboard():

        if g.user["role"] != "admin":
            abort(403)

        with db() as c:

            records = c.execute("""

                SELECT

                    b.reference,

                    b.vehicle_number,

                    b.status,

                    l.name AS location_name,

                    s.label AS slot_label,

                    datetime(
                        b.entry_at,
                        'unixepoch',
                        '+5 hours',
                        '+30 minutes'
                    ) AS entry_time,

                    datetime(
                        b.exit_at,
                        'unixepoch',
                        '+5 hours',
                        '+30 minutes'
                    ) AS exit_time

                FROM local_bookings b

                JOIN managed_locations l
                    ON l.id = b.location_id

                JOIN managed_slots s
                    ON s.id = b.slot_id

                ORDER BY b.id DESC

                LIMIT 50

            """).fetchall()

        return render_template(

            "gate_control.html",

            records=records

        )


    # VERIFY QR CODE

    @app.post("/admin/gate/verify")
    def verify_gate():

        if g.user["role"] != "admin":
            abort(403)


        action = request.form.get("action")

        reference = request.form.get(
            "reference", ""
        ).strip().upper()

        vehicle = request.form.get(
            "vehicle_number", ""
        ).strip().upper()

        vehicle = re.sub(r"[\s-]", "", vehicle)

        qr_file = request.files.get("qr_image")


        if action not in ("entry", "exit"):
            abort(400)


        # SCAN UPLOADED QR IMAGE

        if qr_file and qr_file.filename:

            try:

                raw = qr_file.read(2000001)

                if len(raw) > 2000000:
                    raise ValueError("Image exceeds 2 MB")

                with Image.open(BytesIO(raw)) as image:

                    if image.width * image.height > 4000000:
                        raise ValueError("Image too large")

                    frame = cv2.cvtColor(

                        np.array(image.convert("RGB")),

                        cv2.COLOR_RGB2BGR

                    )


                detector = cv2.QRCodeDetector()

                decoded, _, _ = detector.detectAndDecode(frame)


                if not decoded:

                    flash("Unable to read QR code.")

                    return redirect(url_for("gate_dashboard"))


                reference = decoded.strip().upper()


            except (ValueError, OSError, cv2.error):

                flash("Invalid QR image.")

                return redirect(url_for("gate_dashboard"))


        # VALIDATE BOOKING REFERENCE

        if not re.fullmatch(r"SP-[A-F0-9]{16}", reference):

            flash("Invalid booking reference.")

            return redirect(url_for("gate_dashboard"))


        with db() as c:

            c.execute("BEGIN IMMEDIATE")

            from booking_expiry import expire_bookings

            expire_bookings(c, in_transaction=True)


            booking = c.execute("""

                SELECT

                    b.*,

                    s.status AS slot_status,

                    l.active AS location_active

                FROM local_bookings b

                JOIN managed_slots s
                    ON s.id = b.slot_id

                JOIN managed_locations l
                    ON l.id = b.location_id

                WHERE b.reference = ?

            """, (reference,)).fetchone()


            if not booking:

                flash("Booking not found.")

                return redirect(url_for("gate_dashboard"))


            if booking["vehicle_number"] != vehicle:

                flash("Vehicle number does not match booking.")

                return redirect(url_for("gate_dashboard"))


            now = int(time.time())


            # AUTOMATIC ENTRY

            if action == "entry":

                if (
                    booking["status"] != "reserved"
                    or booking["slot_status"] != "reserved"
                    or booking["location_active"] != 1
                ):

                    flash("Entry denied. Reservation is not valid.")

                    return redirect(url_for("gate_dashboard"))




                if not start_booking_session(
                    c, booking, now
                ):

                    flash("Vehicle already has a session or a booking conflict.")

                    return redirect(
                        url_for("gate_dashboard")
                    )

                c.execute("""

                    UPDATE local_bookings

                    SET status = 'checked_in',
                        entry_at = ?

                    WHERE id = ?

                """, (

                    now,
                    booking["id"]

                ))


                c.execute("""

                    UPDATE managed_slots

                    SET status = 'occupied'

                    WHERE id = ?

                """, (booking["slot_id"],))


                flash("Entry verified. Parking slot occupied.")


            # AUTOMATIC EXIT

            elif action == "exit":

                if (
                    booking["status"] != "checked_in"
                    or booking["slot_status"] != "occupied"
                    or booking["entry_at"] is None
                ):

                    flash("Exit denied. No valid active entry.")

                    return redirect(url_for("gate_dashboard"))




                if not finish_booking_session(
                    c, booking, now
                ):

                    flash("Billing conflict. Exit not recorded.")

                    return redirect(
                        url_for("gate_dashboard")
                    )

                c.execute("""

                    UPDATE local_bookings

                    SET status = 'completed',
                        exit_at = ?

                    WHERE id = ?

                """, (

                    now,
                    booking["id"]

                ))


                c.execute("""

                    UPDATE managed_slots

                    SET status = 'available'

                    WHERE id = ?

                """, (booking["slot_id"],))


                flash("Exit verified. Parking slot released.")


        return redirect(url_for("gate_dashboard"))