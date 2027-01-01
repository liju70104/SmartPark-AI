import csv
import io

from datetime import datetime

from flask import (
    abort,
    g,
    Response
)


def safe_cell(value):

    # Prevent spreadsheet formula injection

    if isinstance(value, str):

        if value.lstrip().startswith(
            ("=", "+", "-", "@")
        ):

            return "'" + value

    return value


def install_analytics_export(app, db):

    @app.get("/admin/reports/export/<report>")
    def export_analytics_report(report):

        user = getattr(g, "user", None)


        if user is None or user["role"] != "admin":

            abort(403)


        queries = {

            "occupancy": """

                SELECT

                    l.name AS parking_location,

                    COUNT(s.id) AS total_slots,

                    SUM(
                        CASE
                            WHEN s.status = 'available'
                            THEN 1 ELSE 0
                        END
                    ) AS available_slots,

                    SUM(
                        CASE
                            WHEN s.status = 'occupied'
                            THEN 1 ELSE 0
                        END
                    ) AS occupied_slots,

                    SUM(
                        CASE
                            WHEN s.status = 'reserved'
                            THEN 1 ELSE 0
                        END
                    ) AS reserved_slots

                FROM managed_locations l

                LEFT JOIN managed_slots s
                    ON s.location_id = l.id

                WHERE l.active = 1

                GROUP BY l.id, l.name

                ORDER BY l.name

            """,


            "bookings": """

                SELECT

                    status,

                    COUNT(*) AS booking_count

                FROM local_bookings

                GROUP BY status

                ORDER BY status

            """,


            "billing": """

                SELECT

                    status,

                    COUNT(*) AS session_count,

                    COALESCE(
                        SUM(
                            CASE
                                WHEN finish IS NOT NULL
                                AND CAST(finish AS TEXT) != ''
                                THEN COALESCE(amount, 0)
                                ELSE 0
                            END
                        ),
                        0
                    ) AS generated_prototype_bills_inr

                FROM sessions

                GROUP BY status

                ORDER BY status

            """

        }


        if report not in queries:

            abort(404)


        with db() as conn:

            cursor = conn.execute(
                queries[report]
            )

            columns = [

                column[0]

                for column in cursor.description

            ]

            rows = cursor.fetchall()


        output = io.StringIO(newline="")

        writer = csv.writer(output)

        writer.writerow(columns)


        for row in rows:

            writer.writerow([

                safe_cell(value)

                for value in row

            ])


        date = datetime.now().strftime(
            "%Y-%m-%d"
        )


        filename = (

            f"SmartPark_{report}_{date}.csv"

        )


        content = output.getvalue().encode(

            "utf-8-sig"

        )


        return Response(

            content,

            content_type="text/csv; charset=utf-8",

            headers={

                "Content-Disposition":
                    f'attachment; filename="{filename}"',

                "Cache-Control":
                    "no-store",

                "X-Content-Type-Options":
                    "nosniff"

            }

        )