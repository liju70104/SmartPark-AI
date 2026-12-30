import secrets
import hmac

from flask import (
    abort,
    g,
    render_template,
    request,
    redirect,
    session,
    url_for
)


def install_floor_admin(app, db):

    @app.route(
        "/admin/parking-floors",
        methods=["GET", "POST"]
    )
    def admin_parking_floors():

        # ADMIN ROLE VALIDATION

        user = getattr(g, "user", None)

        if user is None:

            abort(403)

        if user["role"] != "admin":

            abort(403)


        # Additional form security token

        if "floor_form_token" not in session:

            session["floor_form_token"] = (
                secrets.token_urlsafe(32)
            )


        if request.method == "POST":

            submitted = request.form.get(
                "floor_form_token", ""
            )

            expected = session["floor_form_token"]

            if not hmac.compare_digest(
                submitted,
                expected
            ):

                abort(403)


            location_id = request.form.get(
                "location_id",
                type=int
            )

            floor = request.form.get(
                "floor", ""
            ).strip()


            try:

                slot_ids = sorted(set(

                    int(value)

                    for value in request.form.getlist(
                        "slot_ids"
                    )

                ))

            except ValueError:

                abort(400)


            if (
                not location_id
                or not floor
                or len(floor) > 60
                or not slot_ids
            ):

                abort(400)


            with db() as conn:

                conn.execute("BEGIN IMMEDIATE")


                columns = {

                    row["name"]

                    for row in conn.execute(
                        "PRAGMA table_info(managed_slots)"
                    )

                }


                if "floor" not in columns:

                    conn.execute("""
                        ALTER TABLE managed_slots
                        ADD COLUMN floor TEXT
                    """)


                location = conn.execute("""
                    SELECT id
                    FROM managed_locations
                    WHERE id = ?
                    AND active = 1
                """, (location_id,)).fetchone()


                if location is None:

                    abort(404)


                placeholders = ",".join(
                    "?" for _ in slot_ids
                )


                result = conn.execute(f"""
                    UPDATE managed_slots

                    SET floor = ?

                    WHERE location_id = ?

                    AND status = 'available'

                    AND id IN ({placeholders})

                """, (
                    floor,
                    location_id,
                    *slot_ids
                ))


                if result.rowcount != len(slot_ids):

                    conn.rollback()

                    abort(
                        409,
                        "One or more slots are unavailable."
                    )


                conn.commit()


            session["floor_form_token"] = (
                secrets.token_urlsafe(32)
            )


            return redirect(

                url_for(
                    "admin_parking_floors",
                    location=location_id
                )

            )


        # GET PARKING DATA

        with db() as conn:

            columns = {

                row["name"]

                for row in conn.execute(
                    "PRAGMA table_info(managed_slots)"
                )

            }


            floor_field = (

                "floor"

                if "floor" in columns

                else "NULL AS floor"

            )


            locations = conn.execute("""
                SELECT id, name, address
                FROM managed_locations
                WHERE active = 1
                ORDER BY name
            """).fetchall()


            location_id = request.args.get(
                "location",
                type=int
            )


            if location_id is None and locations:

                location_id = locations[0]["id"]


            slots = conn.execute(f"""
                SELECT

                    id,
                    label,
                    vehicle_type,
                    status,
                    {floor_field}

                FROM managed_slots

                WHERE location_id = ?

                ORDER BY label

            """, (location_id,)).fetchall()


        floors = {}


        for slot in slots:

            name = slot["floor"] or "Unassigned"

            if name not in floors:

                floors[name] = {

                    "total": 0,

                    "available": 0,

                    "occupied": 0,

                    "reserved": 0

                }


            floors[name]["total"] += 1


            if slot["status"] in (
                "available",
                "occupied",
                "reserved"
            ):

                floors[name][slot["status"]] += 1


        return render_template(

            "floor_admin.html",

            locations=locations,

            location_id=location_id,

            slots=slots,

            floors=floors,

            floor_form_token=session[
                "floor_form_token"
            ]

        )