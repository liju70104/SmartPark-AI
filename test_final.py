import unittest
import sqlite3

from pathlib import Path
from datetime import date
from contextlib import closing

from recommendation import distance_km

from demand_prediction import features

from booking_billing import (
    start_booking_session,
    finish_booking_session
)


class SmartParkFinalTests(unittest.TestCase):

    # TEST DATABASE INTEGRITY

    def test_01_database_integrity(self):

        path = Path("smartpark_v3.db").resolve()

        self.assertTrue(path.exists())

        with closing(sqlite3.connect(
            path.as_uri() + "?mode=ro",
            uri=True
        )) as c:

            result = c.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            self.assertEqual(result, "ok")


    # TEST BOOKING SLOT CONSISTENCY

    def test_02_booking_slot_consistency(self):

        path = Path("smartpark_v3.db").resolve()

        with closing(sqlite3.connect(
            path.as_uri() + "?mode=ro",
            uri=True
        )) as c:

            count = c.execute("""

                SELECT COUNT(*)

                FROM local_bookings b

                LEFT JOIN managed_slots s

                    ON s.id = b.slot_id

                WHERE

                    (
                        b.status = 'reserved'

                        AND (
                            s.id IS NULL

                            OR s.status != 'reserved'
                        )
                    )

                    OR

                    (
                        b.status = 'checked_in'

                        AND (
                            s.id IS NULL

                            OR s.status != 'occupied'
                        )
                    )

            """).fetchone()[0]

            self.assertEqual(count, 0)


    # TEST DOUBLE BOOKING CHECK

    def test_03_duplicate_reservations(self):

        path = Path("smartpark_v3.db").resolve()

        with closing(sqlite3.connect(
            path.as_uri() + "?mode=ro",
            uri=True
        )) as c:

            duplicates = c.execute("""

                SELECT slot_id

                FROM local_bookings

                WHERE status IN ('reserved', 'checked_in')

                GROUP BY slot_id

                HAVING COUNT(*) > 1

            """).fetchall()

            self.assertEqual(len(duplicates), 0)


    # TEST HAVERSINE ALGORITHM

    def test_04_distance_algorithm(self):

        result = distance_km(0, 0, 0, 0)

        self.assertEqual(result, 0)

        result = distance_km(0, 0, 0, 1)

        self.assertAlmostEqual(
            result,
            111.195,
            places=2
        )


    # TEST MACHINE LEARNING FEATURES

    def test_05_ml_features(self):

        result = features(
            date(2026, 12, 30),
            10
        )

        self.assertEqual(len(result), 5)

        for value in result:

            self.assertTrue(-1 <= value <= 1)


    # TEST AUTOMATIC BILLING
    # ISOLATED IN-MEMORY DATABASE ONLY

    def test_06_automatic_billing(self):

        with closing(
            sqlite3.connect(":memory:")
        ) as c:

            c.row_factory = sqlite3.Row

            c.executescript("""

                CREATE TABLE managed_locations (

                    id INTEGER PRIMARY KEY,
                    name TEXT,
                    address TEXT,
                    osm_url TEXT

                );

                CREATE TABLE managed_slots (

                    id INTEGER PRIMARY KEY,
                    vehicle_type TEXT

                );

                CREATE TABLE sessions (

                    id INTEGER PRIMARY KEY,

                    place TEXT,
                    address TEXT,
                    vehicle TEXT,
                    vehicle_type TEXT,
                    rate INTEGER,
                    start INTEGER,
                    finish INTEGER,
                    amount INTEGER,
                    status TEXT,
                    osm_url TEXT,
                    user_id INTEGER,
                    booking_id INTEGER UNIQUE

                );

                INSERT INTO managed_locations

                VALUES (1, 'Unit test parking', '', '');

                INSERT INTO managed_slots

                VALUES (1, 'Car');

            """)


            booking = {

                "id": 1,

                "location_id": 1,

                "slot_id": 1,

                "vehicle_number": "TN00TEST01",

                "hourly_rate": 30,

                "user_id": 1,

                "entry_at": 10000

            }


            self.assertTrue(

                start_booking_session(

                    c,

                    booking,

                    10000

                )

            )


            self.assertFalse(

                start_booking_session(

                    c,

                    booking,

                    10000

                )

            )


            self.assertTrue(

                finish_booking_session(

                    c,

                    booking,

                    13601

                )

            )


            record = c.execute(

                "SELECT * FROM sessions"

            ).fetchone()


            # 1 hour + 1 second = 2 billable hours

            self.assertEqual(record["amount"], 60)

            self.assertEqual(record["status"], "unpaid")


            self.assertFalse(

                finish_booking_session(

                    c,

                    booking,

                    14000

                )

            )


    # TEST APPLICATION ROUTES

    def test_07_routes(self):

        from app import app

        routes = {

            rule.rule

            for rule in app.url_map.iter_rules()

        }

        required = {

            "/login",

            "/register",

            "/bookings",

            "/my-vehicles",

            "/parking-catalog",

            "/recommendations",

            "/admin/dashboard",

            "/admin/parking",

            "/admin/gate",

            "/admin/demand"

        }

        self.assertTrue(

            required.issubset(routes),

            f"Missing routes: {required - routes}"

        )


    # TEST UNAUTHENTICATED ACCESS

    def test_08_protected_pages(self):

        from app import app

        with app.test_client() as client:

            for route in [

                "/bookings",

                "/my-vehicles",

                "/admin/dashboard",

                "/admin/gate",

                "/admin/demand"

            ]:

                with self.subTest(route=route):

                    response = client.get(

                        route,

                        follow_redirects=False

                    )

                    self.assertIn(

                        response.status_code,

                        [302, 303, 401, 403]

                    )


if __name__ == "__main__":

    unittest.main(verbosity=2)