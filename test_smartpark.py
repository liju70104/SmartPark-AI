
import unittest
import tempfile
import shutil
import importlib.util
from pathlib import Path


class SmartParkTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        # Use a separate temporary test database.
        # Original project records will not be affected.

        cls.temp = tempfile.TemporaryDirectory()

        source = Path(__file__).resolve().parent / "app.py"

        destination = Path(cls.temp.name) / "app.py"

        shutil.copy2(source, destination)

        spec = importlib.util.spec_from_file_location(
            "smartpark_test_app",
            destination
        )

        module = importlib.util.module_from_spec(spec)

        spec.loader.exec_module(module)

        module.app.config["TESTING"] = True

        cls.client = module.app.test_client()

    @classmethod
    def tearDownClass(cls):

        cls.temp.cleanup()

    def create_session(self, vehicle):

        # Artificial test fixture only.
        # Not a real parking location or reservation.

        response = self.client.post(

            "/api/sessions",

            json={

                "vehicle": vehicle,

                "vehicle_type": "Car",

                "place": "Isolated Test Facility",

                "address": "Automated Test Fixture",

                "rate": 30,

                "authorized": True,

                "osm": "https://www.openstreetmap.org/node/0"

            }

        )

        return response

    # TEST 1 - Homepage

    def test_01_homepage(self):

        # Copy HTML template for the homepage test

        source = (
            Path(__file__).resolve().parent
            / "templates"
        )

        destination = (
            Path(self.temp.name)
            / "templates"
        )

        shutil.copytree(
            source,
            destination,
            dirs_exist_ok=True
        )

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)

    # TEST 2 - Session creation

    def test_02_vehicle_registration(self):

        response = self.create_session("TEST0001")

        self.assertEqual(response.status_code, 200)

    # TEST 3 - Duplicate active vehicle

    def test_03_duplicate_vehicle(self):

        self.create_session("TEST0002")

        response = self.create_session("TEST0002")

        self.assertEqual(response.status_code, 409)

    # TEST 4 - Missing authorization

    def test_04_unauthorized_session(self):

        response = self.client.post(

            "/api/sessions",

            json={

                "vehicle": "TEST0003",

                "vehicle_type": "Car",

                "place": "Test Facility",

                "rate": 30,

                "authorized": False,

                "osm": "https://www.openstreetmap.org/node/0"

            }

        )

        self.assertEqual(response.status_code, 400)

    # TEST 5 - Billing and PDF generation

    def test_05_billing_and_pdf(self):

        response = self.create_session("TEST0004")

        self.assertEqual(response.status_code, 200)

        records = self.client.get(

            "/api/sessions"

        ).get_json()

        session = next(

            record for record in records

            if record["vehicle"] == "TEST0004"

        )

        session_id = session["id"]

        # Generate bill

        response = self.client.post(

            f"/api/sessions/{session_id}/bill"

        )

        self.assertEqual(response.status_code, 200)

        records = self.client.get(

            "/api/sessions"

        ).get_json()

        updated = next(

            record for record in records

            if record["id"] == session_id

        )

        self.assertEqual(updated["status"], "unpaid")

        self.assertEqual(updated["amount"], 30)

        # Verify PDF output

        response = self.client.get(

            f"/api/sessions/{session_id}/pdf"

        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(

            response.mimetype,

            "application/pdf"

        )

        self.assertTrue(

            response.data.startswith(b"%PDF")

        )

    # TEST 6 - Simulated payment workflow

    def test_06_payment_simulation(self):

        self.create_session("TEST0005")

        records = self.client.get(

            "/api/sessions"

        ).get_json()

        session = next(

            record for record in records

            if record["vehicle"] == "TEST0005"

        )

        session_id = session["id"]

        self.client.post(

            f"/api/sessions/{session_id}/bill"

        )

        response = self.client.post(

            f"/api/sessions/{session_id}/simulate-payment",

            json={"method": "UPI"}

        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        self.assertTrue(data["success"])

        self.assertFalse(

            data["real_money_transferred"]

        )

        # Prevent repeated payment simulation

        duplicate = self.client.post(

            f"/api/sessions/{session_id}/simulate-payment",

            json={"method": "UPI"}

        )

        self.assertEqual(duplicate.status_code, 409)

    # TEST 7 - Invalid map coordinates

    def test_07_invalid_coordinates(self):

        response = self.client.get(

            "/api/parking?lat=999&lon=999"

        )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":

    unittest.main(verbosity=2)
