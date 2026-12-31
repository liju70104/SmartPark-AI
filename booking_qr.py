from io import BytesIO

import qrcode

from flask import (
    g,
    abort,
    send_file,
    render_template
)


def install_booking_qr(app, db):

    # BOOKING TICKET PAGE

    @app.get("/bookings/<int:booking_id>/ticket")
    def booking_ticket(booking_id):

        with db() as c:

            booking = c.execute("""

                SELECT

                    b.*,

                    l.name AS location_name,

                    l.address AS location_address,

                    s.label AS slot_label

                FROM local_bookings b

                JOIN managed_locations l
                    ON l.id = b.location_id

                JOIN managed_slots s
                    ON s.id = b.slot_id

                WHERE b.id = ?
                AND b.user_id = ?

            """, (

                booking_id,
                g.user["id"]

            )).fetchone()


        if not booking:
            abort(404)


        if booking["status"] not in ("reserved", "checked_in"):
            abort(409)


        return render_template(

            "booking_ticket.html",

            booking=booking

        )


    # GENERATE QR CODE

    @app.get("/bookings/<int:booking_id>/qr")
    def booking_qr(booking_id):

        with db() as c:

            booking = c.execute("""

                SELECT reference, status

                FROM local_bookings

                WHERE id = ?
                AND user_id = ?

            """, (

                booking_id,
                g.user["id"]

            )).fetchone()


        if not booking:
            abort(404)


        if booking["status"] not in ("reserved", "checked_in"):
            abort(409)


        qr = qrcode.QRCode(

            version=None,

            error_correction=qrcode.constants.ERROR_CORRECT_M,

            box_size=10,

            border=4

        )


        qr.add_data(booking["reference"])

        qr.make(fit=True)


        image = qr.make_image(

            fill_color="black",

            back_color="white"

        )


        buffer = BytesIO()

        image.save(buffer, format="PNG")

        buffer.seek(0)


        response = send_file(

            buffer,

            mimetype="image/png",

            max_age=0

        )

        response.headers["Cache-Control"] = "no-store"

        return response
    