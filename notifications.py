from datetime import datetime, timezone

from flask import (
    abort,
    g,
    render_template
)


def install_notifications(app, db):

    @app.get("/notifications")
    def notifications():

        user = getattr(g, "user", None)

        if user is None:

            abort(403)


        with db() as conn:

            bookings = conn.execute("""
                SELECT

                    b.id,
                    b.reference,
                    b.vehicle_number,
                    b.status,
                    b.entry_at,
                    b.duration_hours,
                    l.name AS location,
                    s.label AS slot

                FROM local_bookings b

                LEFT JOIN managed_locations l
                    ON l.id = b.location_id

                LEFT JOIN managed_slots s
                    ON s.id = b.slot_id

                WHERE b.user_id = ?

                ORDER BY b.id DESC

                LIMIT 50

            """, (user["id"],)).fetchall()


        alerts = []

        now = datetime.now(timezone.utc).timestamp()


        for booking in bookings:

            status = booking["status"]

            location = (
                booking["location"] or "Local Parking"
            )

            slot = booking["slot"] or "Slot unavailable"


            alert = {

                "location": location,

                "slot": slot,

                "vehicle": booking["vehicle_number"],

                "reference": booking["reference"]

            }


            if status == "reserved":

                alert.update({

                    "title": "Booking Confirmed",

                    "message":
                        "Your local parking slot is reserved.",

                    "type": "success"

                })


            elif status == "checked_in":

                alert.update({

                    "title": "Vehicle Checked In",

                    "message":
                        "Your parking session is active.",

                    "type": "info"

                })


                try:

                    entry = float(booking["entry_at"])

                    duration = float(
                        booking["duration_hours"]
                    ) * 3600

                    remaining = entry + duration - now


                    if entry > 0 and duration > 0:

                        if remaining <= 0:

                            alert.update({

                                "title":
                                    "Expected Duration Exceeded",

                                "message":
                                    "Your expected parking duration has ended. Check your active session.",

                                "type": "warning"

                            })


                        elif remaining <= 900:

                            minutes = max(
                                1,
                                int(remaining / 60)
                            )

                            alert.update({

                                "title":
                                    "Parking Duration Reminder",

                                "message":
                                    f"Approximately {minutes} minutes remaining in your expected duration.",

                                "type": "warning"

                            })


                except (TypeError, ValueError):

                    pass


            elif status == "completed":

                alert.update({

                    "title": "Parking Completed",

                    "message":
                        "Your vehicle exit has been recorded.",

                    "type": "success"

                })


            elif status == "cancelled":

                alert.update({

                    "title": "Booking Cancelled",

                    "message":
                        "This parking reservation was cancelled.",

                    "type": "danger"

                })


            else:

                continue


            alerts.append(alert)


        response = app.make_response(

            render_template(

                "notifications.html",

                alerts=alerts

            )

        )

        response.headers["Cache-Control"] = "no-store"

        return response