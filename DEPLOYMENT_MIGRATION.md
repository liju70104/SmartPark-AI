# SmartPark — PostgreSQL migration preview

Apply ONLY to the deployment/postgresql branch, from your project root. The zip
contains four updated source modules, an updated UTF-8 requirements file, a new
database adapter and helper/test scripts. It does not include or replace your
SQLite database, HTML, CSS, JavaScript, .env or screenshots.

## Local check

1. Confirm git branch and clean working tree, then extract files from the ZIP into the project root.
2. Without DATABASE_URL, the app still uses the original smartpark_v3.db.
3. Run: python -m unittest -v test_database_bridge
4. Run: python app.py and test the existing local site.

## PostgreSQL test

Create a dedicated fresh PostgreSQL database/project in Neon. Use its direct
TLS connection string (sslmode=require) in a private environment variable or
your ignored .env file. The signing key SMARTPARK_SECRET_KEY must be explicitly
configured in cloud mode. Never send either value in chat or commit them.

Install the PostgreSQL driver locally:
    python -m pip install "psycopg[binary]>=3.2,<4"

Run:
    python verify_cloud_database.py

The smoke test creates/validates the fresh schema and exercises ID generation,
case-insensitive email matching, booking protection, entry/exit, and rollback.
It rolls back test data; identity sequence numbers may still advance.
Use only a new test database, not a populated production database.

If successful, run the application locally using that DATABASE_URL. Test
registration/OTP, booking, vehicle management, dashboard, QR entry/exit,
expiry, analytics and password reset. Local SMTP remains unchanged for now.

Optional: after reviewing the local mapped parking catalogue to confirm it
contains only publishable OSM data, copy it into the cloud database:
    python seed_cloud_inventory.py --confirm-public-catalogue

The catalogue script does not transfer actual users, passwords, vehicles,
bookings, sessions or managed slot records. Recreate demo parking inventory
and an authorized admin account on the cloud database using the app's admin
tools. The existing offline SQLite import/enrichment/floor/EV utilities remain
SQLite-only. This patch intentionally does not upload customer data.

## Known limits

- Only unit tests and Python compilation were performed in the preparation
  environment. No live PostgreSQL server or full Flask runtime was available.
- The connection bridge supports the SQLite dialect constructs found in the
  supplied application; additional or changed SQL needs review.
- PostgreSQL uses a single advisory lock for write paths to retain the intent
  of SQLite BEGIN IMMEDIATE. This is suitable as a low-traffic prototype
  starting point, not a performance-optimized production design.
- The patch expects a fresh PostgreSQL database, not a schema previously
  created by another migration.
- SMTP to Brevo, Render runtime, production settings, deployment URL, and
  continuous automation limitations still need separate configuration.
- Existing payment simulation must remain a simulation for the academic demo.
- Review and remove temporary CAPTCHA diagnostics before public deployment.
- Do not push or merge until the cloud and local checks pass.
