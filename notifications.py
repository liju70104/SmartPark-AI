from datetime import datetime, timezone, timedelta
from math import ceil

from flask import (
    abort,
    g,
    render_template
)

from booking_expiry import GRACE_PERIOD_SECONDS


IST = timezone(timedelta(hours=5, minutes=30))


def format_time(timestamp):

    if timestamp is None:
        return ""

    return datetime.fromtimestamp(
        int(timestamp),
        tz=IST
    ).strftime("%d %b %Y, %I:%M %p IST")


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
                    b.created_at,
                    b.entry_at,
                    b.exit_at,
                    b.duration_hours,

                    l.name AS location,

                    s.label AS slot,

                    e.expired_at,
                    e.deadline_at

                FROM local_bookings b

                LEFT JOIN managed_locations l
                    ON l.id = b.location_id

                LEFT JOIN managed_slots s
                    ON s.id = b.slot_id

                LEFT JOIN booking_expiry_log e
                    ON e.booking_id = b.id

                WHERE b.user_id = ?

                ORDER BY b.id DESC

                LIMIT 50

            """, (user["id"],)).fetchall()


        alerts = []

        now = datetime.now(
            timezone.utc
        ).timestamp()


        for booking in bookings:

            status = booking["status"]

            alert = {

                "location":
                    booking["location"] or "Local Parking",

                "slot":
                    booking["slot"] or "Slot unavailable",

                "vehicle":
                    booking["vehicle_number"],

                "reference":
                    booking["reference"],

                "time_label":
                    "Booked at: " + format_time(
                        booking["created_at"]
                    )

            }


            # AUTOMATICALLY EXPIRED BOOKING

            if (
                status == "cancelled"
                and booking["expired_at"] is not None
            ):

                alert.update({

                    "title":
                        "Parking Reservation Expired",

                    "message":
                        "Your check-in window has ended. "
                        "This local reservation is no longer valid. "
                        "Please create a new booking if required.",

                    "type":
                        "danger",

                    "time_label":
                        "Expired at: " + format_time(
                            booking["expired_at"]
                        )

                })


            # RESERVED BOOKING

            elif status == "reserved":

                deadline = (
                    booking["created_at"]
                    + GRACE_PERIOD_SECONDS
                )

                remaining = deadline - now

                minutes = max(
                    1,
                    ceil(remaining / 60)
                )


                if remaining <= 0:

                    alert.update({

                        "title":
                            "Check-in Window Ended",

                        "message":
                            "The reservation deadline has passed. "
                            "Awaiting expiry processing.",

                        "type":
                            "danger"

                    })


                elif remaining <= 300:

                    alert.update({

                        "title":
                            "Urgent Check-in Reminder",

                        "message":
                            f"Only {minutes} minute(s) "
                            "remaining to complete check-in. "
                            "Your reservation will expire "
                            "after the deadline.",

                        "type":
                            "warning"

                    })


                else:

                    alert.update({

                        "title":
                            "Booking Confirmed",

                        "message":
                            f"Your local parking slot "
                            f"is reserved. Approximately "
                            f"{minutes} minute(s) remaining "
                            f"to check in.",

                        "type":
                            "success"

                    })


            # ACTIVE PARKING SESSION

            elif status == "checked_in":

                alert.update({

                    "title":
                        "Vehicle Checked In",

                    "message":
                        "Your parking session is active.",

                    "type":
                        "info",

                    "time_label":
                        "Entry at: " + format_time(
                            booking["entry_at"]
                        )

                })


                try:

                    entry = float(
                        booking["entry_at"]
                    )

                    duration = float(
                        booking["duration_hours"]
                    ) * 3600

                    remaining = (
                        entry + duration - now
                    )


                    if entry > 0 and duration > 0:

                        if remaining <= 0:

                            alert.update({

                                "title":
                                    "Expected Duration Exceeded",

                                "message":
                                    "Your expected parking duration "
                                    "has ended. Check your active "
                                    "parking session.",

                                "type":
                                    "warning"

                            })


                        elif remaining <= 900:

                            minutes = max(
                                1,
                                ceil(remaining / 60)
                            )

                            alert.update({

                                "title":
                                    "Parking Duration Reminder",

                                "message":
                                    f"Approximately {minutes} "
                                    "minute(s) remaining in "
                                    "your expected duration.",

                                "type":
                                    "warning"

                            })


                except (TypeError, ValueError):
                    pass


            # COMPLETED PARKING

            elif status == "completed":

                alert.update({

                    "title":
                        "Parking Completed",

                    "message":
                        "Your vehicle exit has been recorded.",

                    "type":
                        "success",

                    "time_label":
                        "Exit at: " + format_time(
                            booking["exit_at"]
                        )

                })


            # MANUALLY CANCELLED BOOKING

            elif status == "cancelled":

                alert.update({

                    "title":
                        "Booking Cancelled",

                    "message":
                        "This parking reservation was cancelled.",

                    "type":
                        "danger"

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