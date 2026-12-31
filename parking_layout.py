from flask import jsonify, g


def install_parking_layout(app, db):

    @app.get("/api/parking-layout")
    def parking_layout_data():

        if not getattr(g, "user", None):
            return jsonify({
                "error": "Authentication required"
            }), 401

        with db() as conn:

            columns = {
                row["name"]
                for row in conn.execute(
                    "PRAGMA table_info(managed_slots)"
                ).fetchall()
            }

            floor_field = (
                "s.floor"
                if "floor" in columns
                else "NULL"
            )

            locations = conn.execute("""
                SELECT id, name, address
                FROM managed_locations
                WHERE active = 1
                ORDER BY name
            """).fetchall()

            result = []

            for location in locations:

                slots = conn.execute(f"""
                    SELECT
                        s.id,
                        s.label,
                        s.vehicle_type,
                        s.status,
                        {floor_field} AS floor,
                        s.ev_zone AS ev_zone

                    FROM managed_slots s

                    WHERE s.location_id = ?

                    ORDER BY s.label
                """, (location["id"],)).fetchall()

                result.append({

                    "id": location["id"],

                    "name": location["name"],

                    "address": location["address"],

                    "slots": [
                        dict(slot)
                        for slot in slots
                    ]

                })

        response = jsonify({
            "locations": result,
            "source": "Local managed parking database",
            "external_live_availability": False
        })

        response.headers["Cache-Control"] = "no-store"

        return response
    