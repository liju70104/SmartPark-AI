# ==========================================
# SMARTPARK - PARKING INVENTORY MANAGEMENT
# ==========================================

import re
import time
import sqlite3

from functools import wraps

from flask import (

    g,

    request,

    redirect,

    url_for,

    render_template,

    flash,

    abort

)


def install_parking_admin(app, db):


    # ==========================================
    # CREATE DATABASE TABLES
    # ==========================================

    with db() as c:

        c.execute("""
            CREATE TABLE IF NOT EXISTS managed_locations (

                id INTEGER PRIMARY KEY,

                name TEXT NOT NULL,

                address TEXT NOT NULL,

                osm_url TEXT,

                hourly_rate INTEGER NOT NULL,

                active INTEGER NOT NULL DEFAULT 1,

                created_at INTEGER NOT NULL

            )
        """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS managed_slots (

                id INTEGER PRIMARY KEY,

                location_id INTEGER NOT NULL,

                label TEXT NOT NULL COLLATE NOCASE,
                floor TEXT,
                ev_zone INTEGER NOT NULL DEFAULT 0,

                vehicle_type TEXT NOT NULL,

                status TEXT NOT NULL DEFAULT 'available'

                    CHECK (
                        status IN (
                            'available',
                            'occupied',
                            'reserved'
                        )
                    ),

                UNIQUE(location_id, label),

                FOREIGN KEY(location_id)
                    REFERENCES managed_locations(id)

            )
        """)


    # ==========================================
    # ADMIN SECURITY
    # ==========================================

    def admin_required(function):

        @wraps(function)

        def protected(*args, **kwargs):

            if not g.user:

                return redirect(
                    url_for("admin_login")
                )

            if g.user["role"] != "admin":

                abort(403)

            return function(*args, **kwargs)

        return protected


    # ==========================================
    # SECURITY AUDIT LOG
    # ==========================================

    def audit(connection, event):

        connection.execute("""
            INSERT INTO security_events (

                event,

                user_id,

                created_at

            )

            VALUES (?, ?, ?)

        """, (

            event,

            g.user["id"],

            int(time.time())

        ))


    # ==========================================
    # PARKING MANAGEMENT PAGE
    # ==========================================

    @app.get("/admin/parking")
    @admin_required
    def admin_parking():

        location_id = request.args.get(
            "location", type=int
        )

        with db() as c:

            locations = c.execute("""
                SELECT

                    managed_locations.*,

                    COUNT(managed_slots.id) AS total_slots,

                    COALESCE(SUM(
                        CASE
                            WHEN managed_slots.status = 'available'
                            THEN 1 ELSE 0
                        END
                    ), 0) AS available,

                    COALESCE(SUM(
                        CASE
                            WHEN managed_slots.status = 'occupied'
                            THEN 1 ELSE 0
                        END
                    ), 0) AS occupied,

                    COALESCE(SUM(
                        CASE
                            WHEN managed_slots.status = 'reserved'
                            THEN 1 ELSE 0
                        END
                    ), 0) AS reserved

                FROM managed_locations

                LEFT JOIN managed_slots
                    ON managed_slots.location_id
                    = managed_locations.id

                GROUP BY managed_locations.id

                ORDER BY managed_locations.id DESC

            """).fetchall()

            selected = None

            slots = []

            if location_id:

                selected = c.execute("""
                    SELECT *
                    FROM managed_locations
                    WHERE id = ?
                """, (location_id,)).fetchone()

                if not selected:

                    abort(404)

                slots = c.execute("""
                    SELECT *
                    FROM managed_slots

                    WHERE location_id = ?

                    ORDER BY id
                """, (location_id,)).fetchall()

        return render_template(

            "parking_admin.html",

            locations=locations,

            selected=selected,

            slots=slots

        )


    # ==========================================
    # ADD PARKING LOCATION
    # ==========================================

    @app.post("/admin/parking/add")
    @admin_required
    def add_parking_location():

        name = request.form.get(
            "name", ""
        ).strip()

        address = request.form.get(
            "address", ""
        ).strip()

        osm_url = request.form.get(
            "osm_url", ""
        ).strip()

        try:

            rate = int(
                request.form.get("rate", "")
            )

        except ValueError:

            rate = -1

        if (

            not 1 <= len(name) <= 120

            or not 1 <= len(address) <= 300

            or not 0 <= rate <= 100000

        ):

            flash(
                "Enter valid parking location details.",
                "error"
            )

            return redirect(
                url_for("admin_parking")
            )

        if osm_url and not re.fullmatch(

            r"https://www\.openstreetmap\.org/"
            r"(node|way|relation)/[0-9]+/?",

            osm_url

        ):

            flash(
                "Enter a valid OpenStreetMap object URL.",
                "error"
            )

            return redirect(
                url_for("admin_parking")
            )

        with db() as c:

            cursor = c.execute("""
                INSERT INTO managed_locations (

                    name,

                    address,

                    osm_url,

                    hourly_rate,

                    created_at

                )

                VALUES (?, ?, ?, ?, ?)

            """, (

                name,

                address,

                osm_url,

                rate,

                int(time.time())

            ))

            location_id = cursor.lastrowid

            audit(
                c,
                f"Parking location {location_id} created"
            )

        flash(

            "Local parking location added.",

            "success"

        )

        return redirect(

            url_for(
                "admin_parking",
                location=location_id
            )

        )


    # ==========================================
    # ADD PARKING SLOTS
    # ==========================================

    @app.post("/admin/parking/<int:location_id>/slots")
    @admin_required
    def add_parking_slot(location_id):

        prefix = request.form.get(
            "prefix", ""
        ).strip().upper()

        vehicle_type = request.form.get(
            "vehicle_type", ""
        )

        try:

            start = int(
                request.form.get("start", "1")
            )

            count = int(
                request.form.get("count", "1")
            )

        except ValueError:

            abort(400)

        if (

            not re.fullmatch(
                r"[A-Z]{1,4}", prefix
            )

            or not 1 <= start <= 10000

            or not 1 <= count <= 100

            or vehicle_type not in (
                "Car", "Bike", "SUV", "EV", "Other"
            )

        ):

            flash("Invalid slot details.", "error")

            return redirect(

                url_for(
                    "admin_parking",
                    location=location_id
                )

            )

        try:

            with db() as c:

                c.execute("BEGIN IMMEDIATE")

                location = c.execute("""
                    SELECT id FROM managed_locations

                    WHERE id = ?
                    AND active = 1

                """, (location_id,)).fetchone()

                if not location:

                    abort(404)

                for number in range(

                    start,

                    start + count

                ):

                    label = f"{prefix}{number}"

                    c.execute("""
                        INSERT INTO managed_slots (

                            location_id,

                            label,

                            vehicle_type,

                            status

                        )

                        VALUES (?, ?, ?, 'available')

                    """, (

                        location_id,

                        label,

                        vehicle_type

                    ))

                audit(

                    c,

                    f"{count} prototype slots created "
                    f"at location {location_id}"

                )

        except sqlite3.IntegrityError:

            flash(

                "One or more slot labels already exist.",

                "error"

            )

        else:

            flash(

                f"{count} parking slots added.",

                "success"

            )

        return redirect(

            url_for(
                "admin_parking",
                location=location_id
            )

        )


    # ==========================================
    # UPDATE SLOT STATUS
    # ==========================================

    @app.post("/admin/slots/<int:slot_id>/status")
    @admin_required
    def update_slot_status(slot_id):

        new_status = request.form.get(
            "status", ""
        )

        if new_status not in (

            "available",

            "occupied",

            "reserved"

        ):

            abort(400)

        with db() as c:

            c.execute("BEGIN IMMEDIATE")

            slot = c.execute("""
                SELECT managed_slots.*

                FROM managed_slots

                JOIN managed_locations

                ON managed_locations.id
                    = managed_slots.location_id

                WHERE managed_slots.id = ?

                AND managed_locations.active = 1

            """, (slot_id,)).fetchone()

            if not slot:

                abort(404)

            c.execute("""
                UPDATE managed_slots

                SET status = ?

                WHERE id = ?

            """, (

                new_status,

                slot_id

            ))

            audit(

                c,

                f"Slot {slot_id}: "
                f"{slot['status']} -> {new_status}"

            )

            location_id = slot["location_id"]

        flash(

            "Parking slot status updated.",

            "success"

        )

        return redirect(

            url_for(
                "admin_parking",
                location=location_id
            )

        )