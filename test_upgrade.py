import unittest
import sqlite3

from pathlib import Path
from contextlib import closing
from urllib.parse import urlsplit

from app import app


class SmartParkUpgradeTests(unittest.TestCase):


    def setUp(self):

        self.client = app.test_client()


    def database(self):

        path = Path(
            "smartpark_v3.db"
        ).resolve()

        self.assertTrue(
            path.is_file(),
            "SmartPark database not found"
        )

        return sqlite3.connect(

            path.as_uri() + "?mode=ro",

            uri=True

        )


    # TEST 01 - ROUTE REGISTRATION

    def test_01_routes(self):

        expected = [

            "/bookings",

            "/my-vehicles",

            "/recommendations",

            "/notifications",

            "/parking-assistant",

            "/api/parking-layout",

            "/admin/dashboard",

            "/admin/parking",

            "/admin/parking-floors",

            "/admin/advanced-analytics",

            "/admin/gate",

            "/admin/demand",

            "/admin/reports/export/<report>"

        ]


        actual = {

            rule.rule

            for rule in app.url_map.iter_rules()

        }


        for route in expected:

            with self.subTest(route=route):

                self.assertIn(route, actual)


    # TEST 02 - UNAUTHENTICATED ACCESS

    def test_02_authentication(self):

        protected = [

            "/bookings",

            "/my-vehicles",

            "/notifications",

            "/parking-assistant",

            "/api/parking-layout",

            "/admin/dashboard",

            "/admin/parking-floors",

            "/admin/advanced-analytics",

            "/admin/reports/export/occupancy"

        ]


        for path in protected:

            with self.subTest(path=path):

                response = self.client.get(

                    path,

                    follow_redirects=False

                )


                self.assertIn(

                    response.status_code,

                    [302, 303, 307, 308, 401, 403]

                )


                if response.status_code in (

                    302, 303, 307, 308

                ):

                    redirect_path = urlsplit(

                        response.headers.get(
                            "Location", ""
                        )

                    ).path


                    self.assertIn(

                        redirect_path,

                        ["/login", "/admin/login"]

                    )


    # TEST 03 - DATABASE INTEGRITY

    def test_03_database_integrity(self):

        with closing(self.database()) as conn:

            result = conn.execute(

                "PRAGMA integrity_check"

            ).fetchone()[0]


            self.assertEqual(

                result,

                "ok"

            )


    # TEST 04 - TABLE VALIDATION

    def test_04_database_tables(self):

        expected = [

            "users",

            "sessions",

            "managed_locations",

            "managed_slots",

            "mapped_parking_catalog",

            "local_bookings"

        ]


        with closing(self.database()) as conn:

            actual = {

                row[0]

                for row in conn.execute("""

                    SELECT name
                    FROM sqlite_master
                    WHERE type = 'table'

                """)

            }


        for table in expected:

            with self.subTest(table=table):

                self.assertIn(table, actual)


    # TEST 05 - FLOOR AND EV CONFIGURATION

    def test_05_slot_columns(self):

        with closing(self.database()) as conn:

            columns = {

                row[1]

                for row in conn.execute(

                    "PRAGMA table_info(managed_slots)"

                )

            }


            self.assertIn("floor", columns)

            self.assertIn("ev_zone", columns)


    # TEST 06 - INVALID SLOT STATUS

    def test_06_slot_status(self):

        with closing(self.database()) as conn:

            invalid = conn.execute("""

                SELECT COUNT(*)

                FROM managed_slots

                WHERE status IS NULL

                OR status NOT IN (

                    'available',

                    'occupied',

                    'reserved'

                )

            """).fetchone()[0]


            self.assertEqual(invalid, 0)


    # TEST 07 - BOOKING SLOT CONSISTENCY

    def test_07_booking_consistency(self):

        with closing(self.database()) as conn:

            invalid = conn.execute("""

                SELECT COUNT(*)

                FROM local_bookings b

                LEFT JOIN managed_slots s
                    ON s.id = b.slot_id

                WHERE b.status IN (
                    'reserved',
                    'checked_in'
                )

                AND (

                    s.id IS NULL

                    OR s.status IS NULL

                    OR s.location_id != b.location_id

                    OR (
                        b.status = 'reserved'
                        AND s.status != 'reserved'
                    )

                    OR (
                        b.status = 'checked_in'
                        AND s.status != 'occupied'
                    )

                )

            """).fetchone()[0]


            self.assertEqual(

                invalid,

                0,

                "Booking and slot status mismatch"

            )


    # TEST 08 - DUPLICATE ACTIVE BOOKINGS

    def test_08_duplicate_slot_bookings(self):

        with closing(self.database()) as conn:

            duplicates = conn.execute("""

                SELECT slot_id, COUNT(*)

                FROM local_bookings

                WHERE status IN (

                    'reserved',

                    'checked_in'

                )

                GROUP BY slot_id

                HAVING COUNT(*) > 1

            """).fetchall()


            self.assertEqual(

                len(duplicates),

                0

            )


    # TEST 09 - EV FLAG VALIDATION

    def test_09_ev_validation(self):

        with closing(self.database()) as conn:

            invalid = conn.execute("""

                SELECT COUNT(*)

                FROM managed_slots

                WHERE ev_zone IS NULL

                OR ev_zone NOT IN (0, 1)

            """).fetchone()[0]


            self.assertEqual(invalid, 0)


    # TEST 10 - STATIC FILES

    def test_10_static_files(self):

        files = [

            "style.css",

            "sidebar-icons.js",

            "admin-sidebar-icons.js",

            "parking-layout.js",

            "parking-layout.css",

            "floor-admin.css",

            "notifications.css",

            "theme.js",

            "theme.css",

            "theme-contrast.js",

            "language.js",

            "language.css",

            "assistant.css",

            "ticket-premium.js",

            "ticket-premium.css",

            "advanced-analytics.css",

            "mobile.js",

            "mobile.css"

        ]


        for filename in files:

            with self.subTest(filename=filename):

                response = self.client.get(

                    "/static/" + filename

                )

                try:

                    self.assertEqual(

                        response.status_code,

                        200

                    )

                finally:

                    response.close()


    # TEST 11 - TEMPLATE VALIDATION

    def test_11_templates(self):

        templates = [

            "index.html",

            "admin.html",

            "bookings.html",

            "booking_ticket.html",

            "floor_admin.html",

            "notifications.html",

            "parking_assistant.html",

            "advanced_analytics.html"

        ]


        for template in templates:

            with self.subTest(template=template):

                compiled = app.jinja_env.get_template(

                    template

                )

                self.assertIsNotNone(compiled)


    # TEST 12 - LOGIN PAGES

    def test_12_login_pages(self):

        for path in [

            "/login",

            "/register",

            "/admin/login"

        ]:

            with self.subTest(path=path):

                response = self.client.get(path)

                self.assertEqual(

                    response.status_code,

                    200

                )



if __name__ == "__main__":

    unittest.main(verbosity=2)