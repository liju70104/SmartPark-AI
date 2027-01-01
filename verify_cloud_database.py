"""Run a rollback-only smoke test against a new SmartPark PostgreSQL database."""
import os
import sqlite3
import time
import uuid
from dotenv import load_dotenv

load_dotenv()
if not os.getenv("DATABASE_URL"):
    raise SystemExit("DATABASE_URL is missing. Refusing to test your SQLite database.")

from app import db
from password_reset import init_tables

def run():
    with db() as c:
        c.execute("BEGIN IMMEDIATE")
        try:
            init_tables(c)
            tables = (
                "sessions", "users", "local_bookings", "managed_locations",
                "managed_slots", "mapped_parking_catalog", "auth_sessions",
                "password_reset_challenges"
            )
            for table in tables:
                if not c.execute(f"PRAGMA table_info({table})").fetchall():
                    raise RuntimeError(f"Missing table: {table}")
            now = int(time.time())
            marker = uuid.uuid4().hex
            email = f"smoke-{marker}@example.invalid"
            uid = c.execute("""
                INSERT INTO users(name,email,password_hash,role,created_at)
                VALUES (?, ?, ?, 'customer', ?)
            """, ("Rollback-only test", email, "not-a-valid-password-hash", now)).lastrowid
            assert c.execute("SELECT id FROM users WHERE email = ?", (email.upper(),)).fetchone()[0] == uid
            location = c.execute("""
                INSERT INTO managed_locations(name,address,hourly_rate,created_at)
                VALUES (?, ?, ?, ?)
            """, ("Rollback-only test", "Demo", 20, now)).lastrowid
            c.execute("""
                INSERT INTO managed_slots(location_id,label,vehicle_type,status)
                VALUES (?, ?, 'Car', 'reserved')
            """, (location, "TEST"))
            slot = c.execute("SELECT id FROM managed_slots WHERE location_id = ?", (location,)).fetchone()[0]
            c.execute("""
                INSERT INTO local_bookings(reference,user_id,location_id,slot_id,
                    vehicle_number,duration_hours,hourly_rate,estimated_amount,status,created_at)
                VALUES (?,?,?,?,?,1,20,20,'reserved',?)
            """, ("TEST-" + marker, uid, location, slot, "TEST-" + marker, now))
            c.execute("SAVEPOINT smoke_trigger")
            try:
                c.execute("UPDATE managed_slots SET status='available' WHERE id=?", (slot,))
            except sqlite3.IntegrityError:
                c.execute("ROLLBACK TO SAVEPOINT smoke_trigger")
            else:
                raise AssertionError("Reservation protection trigger did not reject release")
            c.execute("RELEASE SAVEPOINT smoke_trigger")
            c.execute("UPDATE local_bookings SET status='checked_in',entry_at=? WHERE slot_id=?", (now, slot))
            c.execute("UPDATE managed_slots SET status='occupied' WHERE id=?", (slot,))
            c.execute("UPDATE local_bookings SET status='completed',exit_at=? WHERE slot_id=?", (now, slot))
            c.execute("UPDATE managed_slots SET status='available' WHERE id=?", (slot,))
            print("PASS: tables, generated IDs, case-insensitive email, trigger, booking transitions")
        finally:
            c.rollback()
    print("Smoke test rows rolled back; no demo account or booking retained.")

if __name__ == "__main__":
    run()
