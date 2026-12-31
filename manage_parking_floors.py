import sqlite3

from pathlib import Path
from datetime import datetime


DB = Path("smartpark_v3.db")


def main():

    if not DB.is_file():

        print("SmartPark database not found.")
        return


    with sqlite3.connect(DB) as conn:

        conn.row_factory = sqlite3.Row

        columns = {

            row["name"]

            for row in conn.execute(
                "PRAGMA table_info(managed_slots)"
            )

        }


        if not columns:

            print("Parking slot table not found.")
            return


        # Database backup

        backup = Path(
            "smartpark_floor_backup_"
            + datetime.now().strftime("%Y%m%d_%H%M%S")
            + ".db"
        )

        with sqlite3.connect(backup) as destination:

            conn.backup(destination)

        print("Backup created:", backup)


        # Add floor column without deleting existing data

        if "floor" not in columns:

            conn.execute("""
                ALTER TABLE managed_slots
                ADD COLUMN floor TEXT
            """)

            conn.commit()


        locations = conn.execute("""
            SELECT id, name, address
            FROM managed_locations
            WHERE active = 1
            ORDER BY name
        """).fetchall()


        if not locations:

            print("No locally managed parking locations found.")
            return


        print("\nAVAILABLE MANAGED LOCATIONS")
        print("=" * 50)


        for location in locations:

            print(
                f'{location["id"]} : {location["name"]}'
            )


        try:

            location_id = int(
                input("\nEnter Location ID: ")
            )

        except ValueError:

            print("Invalid location ID.")
            return


        if not any(

            location["id"] == location_id

            for location in locations

        ):

            print("Location not found.")
            return


        slots = conn.execute("""
            SELECT
                id,
                label,
                status,
                vehicle_type,
                floor
            FROM managed_slots
            WHERE location_id = ?
            ORDER BY label
        """, (location_id,)).fetchall()


        if not slots:

            print("No slots available for this location.")
            print("Create slots through Admin Parking first.")
            return


        print("\nPARKING SLOTS")
        print("=" * 70)


        for slot in slots:

            print(

                f'ID: {slot["id"]} | '

                f'Slot: {slot["label"]} | '

                f'Status: {slot["status"]} | '

                f'Floor: {slot["floor"] or "Unassigned"}'

            )


        print("\nFLOOR OPTIONS")

        print("1. Basement 2")
        print("2. Basement 1")
        print("3. Ground Floor")
        print("4. Floor 1")
        print("5. Floor 2")
        print("6. Floor 3")
        print("7. Custom Floor")


        floors = {

            "1": "Basement 2",

            "2": "Basement 1",

            "3": "Ground Floor",

            "4": "Floor 1",

            "5": "Floor 2",

            "6": "Floor 3"

        }


        choice = input(
            "\nChoose floor: "
        ).strip()


        if choice == "7":

            floor = input(
                "Enter custom floor name: "
            ).strip()

        else:

            floor = floors.get(choice)


        if not floor or len(floor) > 60:

            print("Invalid floor name.")
            return


        raw_ids = input(
            "\nEnter Slot IDs separated by commas: "
        )


        try:

            slot_ids = sorted(set(

                int(value.strip())

                for value in raw_ids.split(",")

            ))

        except ValueError:

            print("Invalid slot IDs.")
            return


        allowed_ids = {

            slot["id"]

            for slot in slots

            if slot["status"] == "available"

        }


        if not set(slot_ids).issubset(allowed_ids):

            print("Invalid or unavailable slot selected.")
            print("Only available slots can be assigned.")
            return


        print("\nLocation ID:", location_id)
        print("Selected slots:", slot_ids)
        print("Assigned floor:", floor)


        confirm = input(
            "Confirm assignment? (yes/no): "
        ).strip().lower()


        if confirm != "yes":

            print("Assignment cancelled.")
            return


        conn.execute("BEGIN IMMEDIATE")


        placeholders = ",".join(
            "?" for _ in slot_ids
        )


        result = conn.execute(f"""
            UPDATE managed_slots

            SET floor = ?

            WHERE location_id = ?

            AND status = 'available'

            AND id IN ({placeholders})

        """, (floor, location_id, *slot_ids))


        if result.rowcount != len(slot_ids):

            conn.rollback()

            print("Slot status changed. Assignment cancelled.")

            return


        conn.commit()


        print("\nSUCCESS!")

        print(
            result.rowcount,
            "slots assigned to",
            floor
        )

        print("Parking layout updated.")


if __name__ == "__main__":

    main()