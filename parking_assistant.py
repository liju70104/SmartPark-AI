from flask import (
    abort,
    g,
    render_template,
    request
)


def install_parking_assistant(app, db):

    @app.route(
        "/parking-assistant",
        methods=["GET", "POST"]
    )
    def parking_assistant():

        user = getattr(g, "user", None)

        if user is None:

            abort(403)

        if user["role"] not in (
            "customer",
            "user"
        ):

            abort(403)


        question = ""

        answer = ""

        action = None

        records = []


        if request.method == "POST":

            question = (

                request.form.get("quick")

                or request.form.get("question", "")

            ).strip()[:300]


            text = question.lower()


            # EV PARKING

            if any(word in text for word in (

                "ev parking",

                "ev slot",

                "electric vehicle",

                "charging"

            )):

                with db() as conn:

                    columns = {

                        row["name"]

                        for row in conn.execute(
                            "PRAGMA table_info(managed_slots)"
                        )

                    }


                    if "ev_zone" in columns:

                        records = conn.execute("""
                            SELECT

                                l.name AS location,

                                s.label AS slot,

                                s.status

                            FROM managed_slots s

                            JOIN managed_locations l
                                ON l.id = s.location_id

                            WHERE s.ev_zone = 1

                            AND s.status = 'available'

                            AND l.active = 1

                            ORDER BY l.name, s.label

                            LIMIT 20
                        """).fetchall()


                if records:

                    answer = (
                        "These EV-designated local parking slots "
                        "are currently available."
                    )

                else:

                    answer = (
                        "No available EV-designated slots "
                        "are recorded in the local inventory."
                    )


                answer += (
                    " Real charger availability is not connected."
                )

                action = ("/bookings", "View Parking Slots")


            # USER BOOKINGS

            elif any(word in text for word in (

                "my booking",

                "booking status",

                "reservation status"

            )):

                with db() as conn:

                    records = conn.execute("""
                        SELECT

                            b.reference,

                            l.name AS location,

                            s.label AS slot,

                            b.status

                        FROM local_bookings b

                        LEFT JOIN managed_locations l
                            ON l.id = b.location_id

                        LEFT JOIN managed_slots s
                            ON s.id = b.slot_id

                        WHERE b.user_id = ?

                        ORDER BY b.id DESC

                        LIMIT 5

                    """, (user["id"],)).fetchall()


                if records:

                    answer = (
                        "Here are your five most recent "
                        "booking records."
                    )

                else:

                    answer = "You have no booking records yet."


                action = ("/bookings", "My Bookings")


            # NEARBY PARKING

            elif any(word in text for word in (

                "nearby",

                "nearest",

                "near me",

                "closest"

            )):

                answer = (
                    "Use Smart Recommendations to select your "
                    "current location and compare mapped parking "
                    "facilities by distance, local availability "
                    "and configured parking rates."
                )

                action = (

                    "/recommendations",

                    "Find Recommended Parking"

                )


            # AVAILABLE SLOTS

            elif any(word in text for word in (

                "available",

                "free slot",

                "vacant",

                "parking slots"

            )):

                with db() as conn:

                    records = conn.execute("""
                        SELECT

                            l.name AS location,

                            COUNT(s.id) AS total_slots,

                            SUM(
                                CASE
                                    WHEN s.status = 'available'
                                    THEN 1
                                    ELSE 0
                                END
                            ) AS available_slots

                        FROM managed_locations l

                        LEFT JOIN managed_slots s
                            ON s.location_id = l.id

                        WHERE l.active = 1

                        GROUP BY l.id, l.name

                        ORDER BY available_slots DESC

                        LIMIT 20

                    """).fetchall()


                answer = (

                    "Here is the recorded availability "
                    "at locally managed parking locations. "
                    "External parking operator availability "
                    "is not connected."

                )

                action = ("/bookings", "View Parking Layout")


            # BILLING AND PAYMENT

            elif any(word in text for word in (

                "bill",

                "invoice",

                "payment",

                "receipt",

                "charge"

            )):

                answer = (

                    "Parking charges are calculated using the "
                    "configured hourly rate and recorded parking "
                    "duration. After ending the parking session, "
                    "you can generate a PDF invoice. "

                    "Payment operations in this prototype "
                    "are simulations only. No real money "
                    "is transferred."

                )

                action = (

                    "/",

                    "Open Parking Dashboard"

                )


            # QR ENTRY AND EXIT

            elif any(word in text for word in (

                "qr",

                "entry",

                "exit",

                "ticket"

            )):

                answer = (

                    "Open My Bookings and select View QR Ticket. "
                    "The administrator verifies the booking "
                    "reference and vehicle details during "
                    "entry and exit."

                    "This is a software-only gate verification "
                    "prototype."

                )

                action = ("/bookings", "View QR Ticket")


            # BOOKING GUIDANCE

            elif any(word in text for word in (

                "book",

                "reserve",

                "reservation"

            )):

                answer = (

                    "Open My Bookings, enter your vehicle "
                    "registration number, select an available "
                    "local parking slot, choose your expected "
                    "duration and confirm the reservation."

                )

                action = ("/bookings", "Reserve Parking")


            # GREETING

            elif text in (

                "hi",

                "hello",

                "hey",

                "vanakkam"

            ):

                answer = (

                    "Welcome to SmartPark! I can help you "
                    "find parking slots, check your bookings, "
                    "discover EV zones and understand parking "
                    "billing."

                )


            else:

                answer = (

                    "I could not identify that parking request. "
                    "Try asking about available slots, EV parking, "
                    "my bookings, nearest parking, QR tickets "
                    "or billing."

                )


        return render_template(

            "parking_assistant.html",

            question=question,

            answer=answer,

            records=records,

            action=action

        )