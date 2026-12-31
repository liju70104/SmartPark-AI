from flask import (
    g,
    abort,
    render_template
)

from booking_expiry import GRACE_PERIOD_SECONDS


def install_settings_page(app, db):

    @app.get("/settings")
    def settings_page():

        user = getattr(g, "user", None)

        if user is None:

            abort(403)


        is_admin = user["role"] == "admin"

        database_info = None


        if is_admin:

            with db() as c:

                locations = c.execute("""

                    SELECT COUNT(*)
                    FROM managed_locations

                """).fetchone()[0]


                slots = c.execute("""

                    SELECT COUNT(*)
                    FROM managed_slots

                """).fetchone()[0]


                bookings = c.execute("""

                    SELECT COUNT(*)
                    FROM local_bookings

                """).fetchone()[0]


            database_info = {

                "locations": locations,

                "slots": slots,

                "bookings": bookings

            }


        response = app.make_response(

            render_template(

                "settings.html",

                is_admin=is_admin,

                database_info=database_info,

                grace_minutes=GRACE_PERIOD_SECONDS // 60

            )

        )

        response.headers["Cache-Control"] = "no-store"

        return response
    