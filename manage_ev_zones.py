import sqlite3

from pathlib import Path


DB = Path("smartpark_v3.db")


def main():

    if not DB.is_file():

        print("Database not found.")
        return


    with sqlite3.connect(DB) as conn:

        conn.row_factory = sqlite3.Row


        locations = conn.execute("""
            SELECT id, name
            FROM managed_locations
            WHERE active = 1
            ORDER BY name
        """).fetchall()


        print("\nMANAGED PARKING LOCATIONS")
        print("=" * 40)


        for location in locations:

            print(

                location["id"],

                ":",

                location["name"]

            )


        try:

            location_id = int(
                input("\nEnter Location ID: ")
            )

        except ValueError:

            print("Invalid location ID.")
            return


        slots = conn.execute("""
            SELECT

                id,
                label,
                status,
                ev_zone

            FROM managed_slots

            WHERE location_id = ?

            ORDER BY label

        """, (location_id,)).fetchall()


        if not slots:

            print("No parking slots found.")
            return


        print("\nPARKING SLOTS")
        print("=" * 50)


        for slot in slots:

            print(

                f'ID: {slot["id"]} | '

                f'Slot: {slot["label"]} | '

                f'Status: {slot["status"]} | '

                f'EV Zone: {"Yes" if slot["ev_zone"] else "No"}'

            )


        print("\n1. Designate EV Zone")

        print("2. Remove EV Zone designation")


        choice = input(
            "Choose action: "
        ).strip()


        if choice not in ("1", "2"):

            print("Invalid option.")
            return


        ev_zone = 1 if choice == "1" else 0


        try:

            slot_ids = sorted(set(

                int(value.strip())

                for value in input(

                    "Enter slot IDs separated by commas: "

                ).split(",")

            ))

        except ValueError:

            print("Invalid slot IDs.")
            return


        allowed = {

            slot["id"]

            for slot in slots

            if slot["status"] == "available"

        }


        if not slot_ids or not set(slot_ids).issubset(allowed):

            print("Only available slots can be modified.")
            return


        print("\nSelected slots:", slot_ids)

        print("EV designation:", ev_zone)


        confirm = input(

            "Confirm prototype configuration? (yes/no): "

        ).strip().lower()


        if confirm != "yes":

            print("Cancelled.")
            return


        conn.execute("BEGIN IMMEDIATE")


        placeholders = ",".join(

            "?" for _ in slot_ids

        )


        result = conn.execute(f"""
            UPDATE managed_slots

            SET ev_zone = ?

            WHERE location_id = ?

            AND status = 'available'

            AND id IN ({placeholders})

        """, (

            ev_zone,

            location_id,

            *slot_ids

        ))


        if result.rowcount != len(slot_ids):

            conn.rollback()

            print("Slot availability changed. Cancelled.")
            return


        conn.commit()


        print(

            "SUCCESS:",

            result.rowcount,

            "slots updated."

        )


if __name__ == "__main__":

    main()