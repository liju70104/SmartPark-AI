import math

from flask import (
    g,
    request,
    render_template,
    abort
)


# HAVERSINE DISTANCE ALGORITHM

def distance_km(lat1, lon1, lat2, lon2):

    radius = 6371

    lat1, lon1, lat2, lon2 = map(

        math.radians,

        [lat1, lon1, lat2, lon2]

    )

    dlat = lat2 - lat1

    dlon = lon2 - lon1

    a = (

        math.sin(dlat / 2) ** 2

        + math.cos(lat1)

        * math.cos(lat2)

        * math.sin(dlon / 2) ** 2

    )

    return 2 * radius * math.asin(

        math.sqrt(min(1, max(0, a)))

    )


def install_recommendation(app, db):

    @app.route(
        "/recommendations",
        methods=["GET", "POST"]
    )
    def recommendations():

        if g.user["role"] not in ("customer", "operator"):
            abort(403)


        ranked = []

        unranked = []

        error = ""

        searched = False


        with db() as c:

            anchors = c.execute("""

                SELECT

                    osm_url,

                    name,

                    district,

                    latitude,

                    longitude

                FROM mapped_parking_catalog

                WHERE name IS NOT NULL

                AND TRIM(name) != ''

                ORDER BY name

            """).fetchall()


        if request.method == "POST":

            try:

                anchor = request.form.get(
                    "anchor", ""
                )

                if anchor:

                    selected = next(

                        (
                            row for row in anchors

                            if row["osm_url"] == anchor
                        ),

                        None

                    )

                    if not selected:
                        raise ValueError("Invalid reference location.")

                    lat = float(selected["latitude"])
                    lon = float(selected["longitude"])

                else:

                    lat = float(request.form["latitude"])
                    lon = float(request.form["longitude"])


                radius = float(request.form["radius"])

                budget = float(request.form["budget"])

                vehicle_type = request.form["vehicle_type"]


                if not (

                    -90 <= lat <= 90

                    and -180 <= lon <= 180

                    and 1 <= radius <= 50

                    and 1 <= budget <= 100000

                    and vehicle_type in (
                        "Car", "Bike", "SUV", "EV", "Other"
                    )

                ):

                    raise ValueError("Invalid search details.")


                searched = True


                with db() as c:

                    rows = c.execute("""

                        WITH inventory AS (

                            SELECT

                                RTRIM(l.osm_url, '/') AS osm_key,

                                COUNT(DISTINCT l.id) AS matches,

                                MIN(l.hourly_rate) AS hourly_rate,

                                COUNT(s.id) AS total_slots,

                                SUM(

                                    CASE

                                        WHEN s.vehicle_type = ?

                                        THEN 1 ELSE 0

                                    END

                                ) AS suitable_slots,

                                SUM(

                                    CASE

                                        WHEN s.vehicle_type = ?

                                        AND s.status = 'available'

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

                            m.*,

                            i.matches,

                            i.hourly_rate AS local_rate,

                            i.total_slots,

                            i.suitable_slots,

                            i.available_slots

                        FROM mapped_parking_catalog m

                        LEFT JOIN inventory i

                            ON RTRIM(m.osm_url, '/') = i.osm_key

                    """, (

                        vehicle_type,

                        vehicle_type

                    )).fetchall()


                for row in rows:

                    parking = dict(row)

                    try:

                        plat = float(parking["latitude"])

                        plon = float(parking["longitude"])

                        if not (
                            -90 <= plat <= 90
                            and -180 <= plon <= 180
                        ):
                            continue

                    except (ValueError, TypeError):

                        continue


                    km = distance_km(

                        lat,

                        lon,

                        plat,

                        plon

                    )


                    if km > radius:
                        continue


                    parking["distance_km"] = round(km, 2)


                    # UNKNOWN OPERATOR INVENTORY

                    if (

                        parking["matches"] != 1

                        or not parking["total_slots"]

                        or parking["local_rate"] is None

                    ):

                        parking["reason"] = (

                            "No linked, unambiguous local inventory"

                        )

                        unranked.append(parking)

                        continue


                    # NO AVAILABLE COMPATIBLE SLOT

                    if not parking["available_slots"]:

                        parking["reason"] = (

                            "No suitable local slot available"

                        )

                        unranked.append(parking)

                        continue


                    # BUDGET FILTER

                    if parking["local_rate"] > budget:

                        parking["reason"] = "Above selected budget"

                        unranked.append(parking)

                        continue


                    # WEIGHTED RECOMMENDATION SCORE

                    distance_score = (

                        1 - min(km / radius, 1)

                    ) * 45


                    availability_score = (

                        parking["available_slots"]

                        / parking["suitable_slots"]

                    ) * 35


                    price_score = (

                        1 - min(

                            parking["local_rate"] / budget,

                            1

                        )

                    ) * 20


                    parking["distance_score"] = round(

                        distance_score, 1

                    )

                    parking["availability_score"] = round(

                        availability_score, 1

                    )

                    parking["price_score"] = round(

                        price_score, 1

                    )


                    parking["score"] = round(

                        distance_score

                        + availability_score

                        + price_score,

                        1

                    )


                    ranked.append(parking)


                ranked.sort(

                    key=lambda p: (

                        -p["score"],

                        p["distance_km"]

                    )

                )


                unranked.sort(

                    key=lambda p: p["distance_km"]

                )


            except (ValueError, TypeError, KeyError) as exc:

                error = str(exc)


        return render_template(

            "recommendations.html",

            anchors=anchors,

            ranked=ranked[:30],

            unranked=unranked[:50],

            searched=searched,

            error=error

        )