import re
import time
import sqlite3

from flask import (
    g,
    request,
    render_template,
    redirect,
    url_for,
    flash,
    abort
)


VEHICLE_TYPES = ("Car", "Bike", "SUV", "EV", "Other")


def install_vehicles(app, db):

    with db() as c:

        c.execute("""

            CREATE TABLE IF NOT EXISTS user_vehicles (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER NOT NULL,

                vehicle_number TEXT NOT NULL,

                vehicle_type TEXT NOT NULL,

                nickname TEXT NOT NULL DEFAULT '',

                created_at INTEGER NOT NULL,

                UNIQUE(user_id, vehicle_number),

                FOREIGN KEY(user_id) REFERENCES users(id)

            )

        """)


    # MY VEHICLES PAGE

    @app.get("/my-vehicles")
    def my_vehicles():

        if g.user["role"] not in ("customer", "operator"):
            abort(403)

        selected = request.args.get("vehicle", type=int)

        history = []
        selected_vehicle = None

        with db() as c:

            vehicles = c.execute("""

                SELECT *

                FROM user_vehicles

                WHERE user_id = ?

                ORDER BY id DESC

            """, (g.user["id"],)).fetchall()


            if selected is not None:

                selected_vehicle = c.execute("""

                    SELECT *

                    FROM user_vehicles

                    WHERE id = ?
                    AND user_id = ?

                """, (

                    selected,
                    g.user["id"]

                )).fetchone()


                if not selected_vehicle:
                    abort(404)


                history = c.execute("""

                    SELECT *

                    FROM sessions

                    WHERE user_id = ?

                    AND REPLACE(
                        REPLACE(UPPER(vehicle), ' ', ''),
                        '-', ''
                    ) = ?

                    ORDER BY id DESC

                """, (

                    g.user["id"],

                    selected_vehicle["vehicle_number"]

                )).fetchall()


        return render_template(

            "vehicles.html",

            vehicles=vehicles,

            vehicle_types=VEHICLE_TYPES,

            selected_vehicle=selected_vehicle,

            history=history

        )


    # ADD VEHICLE

    @app.post("/my-vehicles/add")
    def add_vehicle():

        if g.user["role"] not in ("customer", "operator"):
            abort(403)

        number = request.form.get(
            "vehicle_number", ""
        ).strip().upper()

        number = re.sub(r"[\s-]", "", number)

        vehicle_type = request.form.get(
            "vehicle_type", ""
        )

        nickname = request.form.get(
            "nickname", ""
        ).strip()


        if (

            not re.fullmatch(r"[A-Z0-9]{6,15}", number)

            or not any(ch.isdigit() for ch in number)

            or vehicle_type not in VEHICLE_TYPES

            or len(nickname) > 50

        ):

            flash("Invalid vehicle information.")

            return redirect(url_for("my_vehicles"))


        try:

            with db() as c:

                c.execute("""

                    INSERT INTO user_vehicles (

                        user_id,

                        vehicle_number,

                        vehicle_type,

                        nickname,

                        created_at

                    )

                    VALUES (?, ?, ?, ?, ?)

                """, (

                    g.user["id"],

                    number,

                    vehicle_type,

                    nickname,

                    int(time.time())

                ))


            flash("Vehicle added successfully.")


        except sqlite3.IntegrityError:

            flash("Vehicle already exists in your account.")


        return redirect(url_for("my_vehicles"))


    # UPDATE VEHICLE

    @app.post("/my-vehicles/<int:vehicle_id>/edit")
    def edit_vehicle(vehicle_id):

        if g.user["role"] not in ("customer", "operator"):
            abort(403)

        nickname = request.form.get(
            "nickname", ""
        ).strip()

        vehicle_type = request.form.get(
            "vehicle_type", ""
        )


        if (
            len(nickname) > 50
            or vehicle_type not in VEHICLE_TYPES
        ):

            flash("Invalid vehicle details.")

            return redirect(url_for("my_vehicles"))


        with db() as c:

            result = c.execute("""

                UPDATE user_vehicles

                SET nickname = ?,
                    vehicle_type = ?

                WHERE id = ?
                AND user_id = ?

            """, (

                nickname,

                vehicle_type,

                vehicle_id,

                g.user["id"]

            ))


            if result.rowcount != 1:
                abort(404)


        flash("Vehicle updated successfully.")

        return redirect(url_for("my_vehicles"))


    # REMOVE SAVED VEHICLE

    @app.post("/my-vehicles/<int:vehicle_id>/delete")
    def delete_vehicle(vehicle_id):

        if g.user["role"] not in ("customer", "operator"):
            abort(403)

        with db() as c:

            result = c.execute("""

                DELETE FROM user_vehicles

                WHERE id = ?
                AND user_id = ?

            """, (

                vehicle_id,

                g.user["id"]

            ))


            if result.rowcount != 1:
                abort(404)


        flash("Saved vehicle removed.")

        return redirect(url_for("my_vehicles"))


    # CONNECT SAVED VEHICLES WITH BOOKINGS

    @app.context_processor
    def booking_vehicle_options():

        user = getattr(g, "user", None)

        if not user or request.endpoint != "bookings_home":

            return {"saved_vehicles": []}


        with db() as c:

            records = c.execute("""

                SELECT *

                FROM user_vehicles

                WHERE user_id = ?

                ORDER BY nickname, vehicle_number

            """, (user["id"],)).fetchall()


        return {"saved_vehicles": records}