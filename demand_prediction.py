import math

from collections import Counter

from datetime import (
    datetime,
    date,
    timedelta,
    timezone
)

from flask import (
    g,
    request,
    render_template,
    redirect,
    url_for,
    flash,
    abort
)

from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import mean_absolute_error


IST = timezone(timedelta(hours=5, minutes=30))


# FEATURE ENGINEERING

def features(day, hour):

    return [

        math.sin(2 * math.pi * hour / 24),

        math.cos(2 * math.pi * hour / 24),

        math.sin(2 * math.pi * day.weekday() / 7),

        math.cos(2 * math.pi * day.weekday() / 7),

        int(day.weekday() >= 5)

    ]


def install_demand_prediction(app, db):

    # OBSERVATION COVERAGE TABLE

    with db() as c:

        c.execute("""

            CREATE TABLE IF NOT EXISTS demand_observed_days (

                location_id INTEGER NOT NULL,

                observed_date TEXT NOT NULL,

                confirmed_by INTEGER NOT NULL,

                confirmed_at INTEGER NOT NULL,

                PRIMARY KEY(location_id, observed_date),

                FOREIGN KEY(location_id)
                    REFERENCES managed_locations(id),

                FOREIGN KEY(confirmed_by)
                    REFERENCES users(id)

            )

        """)


    # ADMIN DEMAND DASHBOARD

    @app.get("/admin/demand")
    def demand_dashboard():

        if g.user["role"] != "admin":
            abort(403)


        today = datetime.now(IST).date()

        tomorrow = today + timedelta(days=1)

        location_id = request.args.get(
            "location", type=int
        )


        with db() as c:

            locations = c.execute("""

                SELECT id, name, created_at

                FROM managed_locations

                WHERE active = 1

                ORDER BY name

            """).fetchall()


            if location_id is None and locations:

                location_id = locations[0]["id"]


            if location_id is not None and not any(

                row["id"] == location_id

                for row in locations

            ):

                abort(404)


            rows = c.execute("""

                SELECT entry_at

                FROM local_bookings

                WHERE location_id = ?

                AND entry_at IS NOT NULL

                AND status IN ('checked_in', 'completed')

            """, (location_id,)).fetchall()


            observed = c.execute("""

                SELECT observed_date

                FROM demand_observed_days

                WHERE location_id = ?

                ORDER BY observed_date

            """, (location_id,)).fetchall()


        observed_days = [

            date.fromisoformat(row["observed_date"])

            for row in observed

            if row["observed_date"] < today.isoformat()

        ]


        hourly_counts = Counter()

        daily_counts = Counter()


        # PREPROCESS RECORDED PARKING DATA

        for row in rows:

            dt = datetime.fromtimestamp(
                row["entry_at"], IST
            )

            hourly_counts[(dt.date(), dt.hour)] += 1

            daily_counts[dt.date()] += 1


        today_history = [

            {

                "hour": f"{hour:02d}:00",

                "count": hourly_counts[(today, hour)]

            }

            for hour in range(
                datetime.now(IST).hour + 1
            )

        ]


        training_entries = sum(

            daily_counts[day]

            for day in observed_days

        )


        active_days = sum(

            daily_counts[day] > 0

            for day in observed_days

        )


        forecast = []

        mae = None

        baseline_mae = None

        peak = None

        max_prediction = 1

        train_hours = 0

        test_hours = 0


        # MINIMUM DATA REQUIREMENT

        if (

            len(observed_days) >= 7

            and training_entries >= 20

            and active_days >= 3

        ):

            # CHRONOLOGICAL TRAIN / TEST SPLIT

            test_days = max(

                2,

                math.ceil(
                    len(observed_days) * 0.2
                )

            )

            train_dates = observed_days[:-test_days]

            test_dates = observed_days[-test_days:]


            X_train = []

            y_train = []

            X_test = []

            y_test = []


            for day in train_dates:

                for hour in range(24):

                    X_train.append(features(day, hour))

                    y_train.append(

                        hourly_counts[(day, hour)]

                    )


            for day in test_dates:

                for hour in range(24):

                    X_test.append(features(day, hour))

                    y_test.append(

                        hourly_counts[(day, hour)]

                    )


            train_hours = len(y_train)

            test_hours = len(y_test)


            # TRAIN RANDOM FOREST MODEL

            model = RandomForestRegressor(

                n_estimators=100,

                max_depth=8,

                min_samples_leaf=2,

                random_state=42,

                n_jobs=1

            )


            model.fit(X_train, y_train)


            # MODEL EVALUATION

            predicted = model.predict(X_test)

            mae = round(

                float(mean_absolute_error(

                    y_test,

                    predicted

                )),

                3

            )


            baseline = [

                sum(y_train) / len(y_train)

            ] * len(y_test)


            baseline_mae = round(

                float(mean_absolute_error(

                    y_test,

                    baseline

                )),

                3

            )


            # RETRAIN USING ALL OBSERVED DATA

            model.fit(

                X_train + X_test,

                y_train + y_test

            )


            # NEXT DAY HOURLY PREDICTION

            for hour in range(24):

                prediction = model.predict([

                    features(tomorrow, hour)

                ])[0]


                forecast.append({

                    "hour": f"{hour:02d}:00",

                    "count": round(

                        max(0, float(prediction)),

                        2

                    )

                })


            peak = max(

                forecast,

                key=lambda item: item["count"]

            )


            max_prediction = max(

                1,

                max(item["count"] for item in forecast)

            )


        return render_template(

            "demand_prediction.html",

            locations=locations,

            location_id=location_id,

            today=today.isoformat(),

            yesterday=(today - timedelta(days=1)).isoformat(),

            tomorrow=tomorrow.isoformat(),

            observed_days=observed_days,

            recorded_entries=len(rows),

            training_entries=training_entries,

            active_days=active_days,

            today_history=today_history,

            train_hours=train_hours,

            test_hours=test_hours,

            forecast=forecast,

            mae=mae,

            baseline_mae=baseline_mae,

            peak=peak,

            max_prediction=max_prediction

        )


    # CONFIRM COMPLETE OBSERVATION DAY

    @app.post("/admin/demand/observe")
    def confirm_observation():

        if g.user["role"] != "admin":
            abort(403)


        location_id = request.form.get(

            "location_id",

            type=int

        )


        try:

            day = date.fromisoformat(

                request.form["observed_date"]

            )

        except (ValueError, KeyError):

            abort(400)


        action = request.form.get("action", "confirm")

        if action not in ("confirm", "remove"):
            abort(400)


        with db() as c:

            location = c.execute("""

                SELECT created_at

                FROM managed_locations

                WHERE id = ?

                AND active = 1

            """, (location_id,)).fetchone()


            if not location:
                abort(404)


            creation_day = datetime.fromtimestamp(

                location["created_at"], IST

            ).date()


            if action == "remove":

                c.execute("""

                    DELETE FROM demand_observed_days

                    WHERE location_id = ?

                    AND observed_date = ?

                """, (

                    location_id,

                    day.isoformat()

                ))


                flash("Observation confirmation removed.")


            else:

                if not (

                    creation_day < day

                    < datetime.now(IST).date()

                ):

                    flash("Select a completed day after location creation.")

                    return redirect(url_for(

                        "demand_dashboard",

                        location=location_id

                    ))


                if request.form.get("confirmed") != "yes":

                    flash("Confirm that the day's entry records are complete.")

                    return redirect(url_for(

                        "demand_dashboard",

                        location=location_id

                    ))


                c.execute("""

                    INSERT OR IGNORE INTO demand_observed_days (

                        location_id,

                        observed_date,

                        confirmed_by,

                        confirmed_at

                    )

                    VALUES (?, ?, ?, ?)

                """, (

                    location_id,

                    day.isoformat(),

                    g.user["id"],

                    int(datetime.now(IST).timestamp())

                ))


                flash("Observation day confirmed.")


        return redirect(url_for(

            "demand_dashboard",

            location=location_id

        ))