import os
import requests

from html import escape
from flask import current_app


def notify_booking_event(db, user_id, reference, event):

    if event not in ("reserved", "cancelled"):
        return False

    try:

        with db() as conn:

            booking = conn.execute("""
                SELECT
                    b.reference,
                    b.vehicle_number,
                    b.duration_hours,
                    b.status,
                    u.email,
                    l.name AS location_name,
                    s.label AS slot_label

                FROM local_bookings b

                JOIN users u
                    ON u.id = b.user_id

                JOIN managed_locations l
                    ON l.id = b.location_id

                JOIN managed_slots s
                    ON s.id = b.slot_id

                WHERE b.reference = ?
                    AND b.user_id = ?
                    AND b.status = ?
                    AND u.email_verified = 1

            """, (
                reference,
                user_id,
                event
            )).fetchone()

        if not booking:
            return False

        confirmed = event == "reserved"

        title = (
            "Booking Confirmed!"
            if confirmed
            else "Booking Cancelled"
        )

        color = "#51dca0" if confirmed else "#ff9292"

        icon = "&#10004;" if confirmed else "&#10006;"

        description = (
            "Your parking space has been successfully reserved."
            if confirmed
            else "Your parking reservation has been cancelled."
        )

        ref = escape(str(booking["reference"]))
        location = escape(str(booking["location_name"]))
        slot = escape(str(booking["slot_label"]))
        vehicle = escape(str(booking["vehicle_number"]))
        duration = escape(str(booking["duration_hours"]))
        status = escape(str(booking["status"]).title())

        html = f"""
        <html>
        <body style="margin:0;background:#e9eff5;
                     font-family:Arial,sans-serif;">

        <table width="100%" cellspacing="0" cellpadding="0">
        <tr>
        <td align="center" style="padding:24px 12px;">

        <table width="100%" cellspacing="0" cellpadding="0"
               style="max-width:580px;background:#101b2d;
                      border-radius:18px;overflow:hidden;">

        <tr>
        <td align="center"
            style="padding:28px;background:#102b40;
                   border-bottom:3px solid #49d6df;">

        <img
         src="https://smartpark-ai-u5zh.onrender.com/static/images/smartpark-logo.png"
         width="56" alt="SmartPark Logo">

        <h1 style="color:white;font-size:26px;">
        Smart<span style="color:#49d6df;">Park</span> AI
        </h1>

        </td>
        </tr>

        <tr>
        <td align="center" style="padding:30px 20px;">

        <div style="font-size:48px;color:{color};">
        {icon}
        </div>

        <h2 style="color:{color};">{title}</h2>

        <p style="color:#a7b9cc;line-height:1.7;">
        {description}
        </p>

        </td>
        </tr>

        <tr>
        <td style="padding:0 24px 24px;">

        <div style="background:#162c3e;padding:24px;
                    border:1px solid #347583;border-radius:14px;
                    color:#eaf6ff;">

        <p style="color:#72dce1;font-size:11px;
                  letter-spacing:2px;">
        BOOKING REFERENCE
        </p>

        <h2 style="color:#65e6e5;">{ref}</h2>

        <hr style="border:0;border-top:1px solid #305365;">

        <p>Parking location: <b>{location}</b></p>
        <p>Parking slot: <b>{slot}</b></p>
        <p>Vehicle number: <b>{vehicle}</b></p>
        <p>Duration: <b>{duration} hours</b></p>

        <p>Status: <b style="color:{color};">{status}</b></p>

        </div>

        </td>
        </tr>

        <tr>
        <td align="center" style="padding:0 24px 30px;">

        <a href="https://smartpark-ai-u5zh.onrender.com/bookings"
           style="display:inline-block;background:#49d6df;
                  color:#101b2d;padding:15px 28px;
                  border-radius:9px;text-decoration:none;
                  font-weight:bold;">

        View My Bookings

        </a>

        </td>
        </tr>

        <tr>
        <td align="center"
            style="background:#0b1422;padding:24px;
                   color:#8299af;font-size:12px;">

        <p style="color:#49d6df;font-weight:bold;">
        SmartPark AI
        </p>

        <p>Intelligent Parking. Secure Access.</p>

        <p>&copy; 2027 SmartPark AI.</p>

        <p>This is an automated booking notification.</p>

        </td>
        </tr>

        </table>

        </td>
        </tr>
        </table>

        </body>
        </html>
        """

        api_key = os.getenv("BREVO_API_KEY")
        sender_email = os.getenv("BREVO_SENDER_EMAIL")
        sender_name = os.getenv(
            "BREVO_SENDER_NAME",
            "SmartPark AI"
        )

        if not api_key or not sender_email:
            return False

        response = requests.post(
            "https://api.brevo.com/v3/smtp/email",

            headers={
                "api-key": api_key,
                "accept": "application/json",
                "content-type": "application/json"
            },

            json={
                "sender": {
                    "name": sender_name,
                    "email": sender_email
                },
                "to": [
                    {"email": booking["email"]}
                ],
                "subject": f"SmartPark AI - {title}",
                "htmlContent": html
            },

            timeout=(3, 8)
        )

        if response.status_code == 201:
            current_app.logger.info(
                "Booking notification accepted"
            )
            return True

        current_app.logger.warning(
            "Booking email failed: HTTP %s",
            response.status_code
        )

        return False

    except Exception:

        current_app.logger.warning(
            "Booking notification could not be delivered"
        )

        return False