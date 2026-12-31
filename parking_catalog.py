import math

from flask import (
    request,
    render_template
)


def install_parking_catalog(app, db):

    @app.get("/parking-catalog")
    def parking_catalog():

        search = request.args.get(
            "q", ""
        ).strip()[:150]

        category = request.args.get(
            "category", "all"
        )

        district = request.args.get(
            "district", "all"
        ).strip()[:100]

        named = request.args.get(
            "named", "yes"
        )

        page = max(

            1,

            request.args.get(
                "page", 1, type=int
            )

        )

        per_page = 50

        conditions = []

        params = []


        # SEARCH BY NAME, ADDRESS,
        # DISTRICT OR OPERATOR

        if search:

            conditions.append("""
                (
                    p.name LIKE ?

                    OR p.address LIKE ?

                    OR p.district LIKE ?

                    OR p.operator LIKE ?

                    OR p.osm_url LIKE ?
                )
            """)

            term = f"%{search}%"

            params.extend([term] * 5)


        # CATEGORY FILTER

        if category in (

            "parking",

            "motorcycle_parking",

            "bicycle_parking"

        ):

            conditions.append("p.category = ?")

            params.append(category)

        else:

            category = "all"


        # DISTRICT FILTER

        if district != "all":

            conditions.append("p.district = ?")

            params.append(district)


        # NAMED PARKING FILTER

        if named == "yes":

            conditions.append("""
                p.name IS NOT NULL

                AND TRIM(p.name) != ''
            """)

        else:

            named = "all"


        where = ""

        if conditions:

            where = " WHERE " + " AND ".join(
                conditions
            )


        with db() as c:


            # TOTAL PARKING COUNT

            total_catalogue = c.execute("""
                SELECT COUNT(*)
                FROM mapped_parking_catalog
            """).fetchone()[0]


            # NAMED PARKING COUNT

            named_count = c.execute("""
                SELECT COUNT(*)

                FROM mapped_parking_catalog

                WHERE name IS NOT NULL

                AND TRIM(name) != ''

            """).fetchone()[0]


            # DISTRICT LIST

            districts = c.execute("""
                SELECT DISTINCT district

                FROM mapped_parking_catalog

                WHERE district IS NOT NULL

                ORDER BY district

            """).fetchall()


            # FILTERED COUNT

            total = c.execute(

                "SELECT COUNT(*) "
                "FROM mapped_parking_catalog p "

                + where,

                params

            ).fetchone()[0]


            # PAGINATION

            total_pages = max(

                1,

                math.ceil(total / per_page)

            )

            page = min(page, total_pages)

            offset = (page - 1) * per_page


            # PARKING RECORDS AND
            # LINKED LOCAL SLOT INVENTORY

            records = c.execute(

                """
                WITH inventory AS (

                    SELECT

                        RTRIM(l.osm_url, '/') AS link,

                        COUNT(DISTINCT l.id) AS matches,

                        COUNT(s.id) AS total_slots,

                        SUM(
                            CASE
                                WHEN s.status = 'available'
                                THEN 1 ELSE 0
                            END
                        ) AS available_slots

                    FROM managed_locations l

                    LEFT JOIN managed_slots s

                        ON s.location_id = l.id

                    WHERE l.active = 1

                    AND l.osm_url IS NOT NULL

                    AND TRIM(l.osm_url) != ''

                    GROUP BY RTRIM(l.osm_url, '/')

                )

                SELECT

                    p.*,

                    inventory.matches,

                    inventory.total_slots,

                    inventory.available_slots

                FROM mapped_parking_catalog p

                LEFT JOIN inventory

                    ON RTRIM(p.osm_url, '/')
                    = inventory.link

                """

                + where +

                """
                ORDER BY

                    p.name IS NULL,

                    p.district,

                    p.name,

                    p.osm_id

                LIMIT ? OFFSET ?

                """,

                params + [per_page, offset]

            ).fetchall()


            # MAP MARKERS

            points = c.execute(

                """
                SELECT

                    p.osm_id,

                    p.osm_type,

                    p.name,

                    p.district,

                    p.latitude,

                    p.longitude,

                    p.category,

                    p.osm_url

                FROM mapped_parking_catalog p
                """

                + where +

                """
                ORDER BY p.osm_type, p.osm_id

                LIMIT 2500
                """,

                params

            ).fetchall()


            updated = c.execute("""
                SELECT MAX(imported_at)

                FROM mapped_parking_catalog

            """).fetchone()[0]


        return render_template(

            "parking_catalog.html",

            records=records,

            points=[dict(row) for row in points],

            total=total,

            total_catalogue=total_catalogue,

            named_count=named_count,

            districts=districts,

            district=district,

            named=named,

            search=search,

            category=category,

            page=page,

            total_pages=total_pages,

            updated=updated

        )