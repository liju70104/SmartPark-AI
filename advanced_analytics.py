from flask import abort, g, render_template


def install_advanced_analytics(app, db):

    @app.get("/admin/advanced-analytics")
    def advanced_analytics():

        user = getattr(g, "user", None)


        if user is None or user["role"] != "admin":

            abort(403)


        with db() as conn:


            # LOCATION-WISE INVENTORY

            locations = conn.execute("""
                SELECT

                    l.name,

                    COUNT(s.id) AS total,

                    SUM(
                        CASE
                            WHEN s.status = 'available'
                            THEN 1 ELSE 0
                        END
                    ) AS available,

                    SUM(
                        CASE
                            WHEN s.status = 'occupied'
                            THEN 1 ELSE 0
                        END
                    ) AS occupied,

                    SUM(
                        CASE
                            WHEN s.status = 'reserved'
                            THEN 1 ELSE 0
                        END
                    ) AS reserved

                FROM managed_locations l

                LEFT JOIN managed_slots s
                    ON s.location_id = l.id

                WHERE l.active = 1

                GROUP BY l.id, l.name

                ORDER BY l.name

            """).fetchall()


            # TOTAL SLOT COUNTS

            total = sum(

                row["total"]

                for row in locations

            )


            available = sum(

                row["available"]

                for row in locations

            )


            occupied = sum(

                row["occupied"]

                for row in locations

            )


            reserved = sum(

                row["reserved"]

                for row in locations

            )


            unknown = max(

                0,

                total - available - occupied - reserved

            )


            # BOOKING STATUS DISTRIBUTION

            booking_status = conn.execute("""
                SELECT

                    status,

                    COUNT(*) AS count

                FROM local_bookings

                GROUP BY status

                ORDER BY count DESC

            """).fetchall()


            # VEHICLE DISTRIBUTION

            vehicles = conn.execute("""
                SELECT

                    COALESCE(
                        vehicle_type,
                        'Unknown'
                    ) AS vehicle_type,

                    COUNT(*) AS count

                FROM sessions

                GROUP BY vehicle_type

                ORDER BY count DESC

            """).fetchall()


            # RECORDED BILLING DATA

            payments = conn.execute("""
                SELECT

                    status,

                    COUNT(*) AS count,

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
                    ) AS amount

                FROM sessions

                GROUP BY status

                ORDER BY count DESC

            """).fetchall()


        total_bills = sum(

            row["amount"] or 0

            for row in payments

        )


        total_bookings = sum(

            row["count"]

            for row in booking_status

        )


        total_sessions = sum(

            row["count"]

            for row in vehicles

        )


        return render_template(

            "advanced_analytics.html",

            locations=locations,

            total=total,

            available=available,

            occupied=occupied,

            reserved=reserved,

            unknown=unknown,

            total_bookings=total_bookings,

            total_sessions=total_sessions,

            total_bills=total_bills,

            booking_status=booking_status,

            vehicles=vehicles,

            payments=payments

        )