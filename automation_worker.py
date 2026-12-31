import time
import sqlite3
from datetime import datetime

from app import app, db

from booking_expiry import expire_bookings


SCAN_INTERVAL = 10


def timestamp():

    return datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )


def run_worker():

    print("=" * 55)
    print("SMARTPARK AI - AUTOMATION ENGINE")
    print("=" * 55)
    print("Check-in window : 15 minutes")
    print("Scan interval   : 10 seconds")
    print("Worker status   : ACTIVE")
    print("Press CTRL+C to stop")
    print("=" * 55)

    try:

        while True:

            try:

                with app.app_context():

                    with db() as c:

                        expired_count = expire_bookings(c)

                        c.commit()

                print(
                    f"[{timestamp()}] "
                    f"Scan completed | "
                    f"Expired bookings: {expired_count}",
                    flush=True
                )

            except sqlite3.Error as error:

                print(
                    f"[{timestamp()}] "
                    f"Database error: {error}",
                    flush=True
                )

            time.sleep(SCAN_INTERVAL)

    except KeyboardInterrupt:

        print("\n")
        print("=" * 55)
        print("AUTOMATION WORKER STOPPED")
        print("=" * 55)


if __name__ == "__main__":

    run_worker()
    