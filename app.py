
from flask import (
    Flask, render_template, request,
    redirect, url_for, session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from functools import wraps
from db import get_db_connection

app = Flask(__name__)

app.secret_key = "wanderly_secret_key_2026"
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for("login"))

        return f(*args, **kwargs)

    return decorated_function

# Home page
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT user_id, full_name, email, password FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user and check_password_hash(user["password"], password):

            session["user_id"] = user["user_id"]
            session["user_name"] = user["full_name"]
            session["user_email"] = user["email"]

            return redirect(url_for("home"))

        else:
            return render_template(
                "login.html",
                error="Invalid email or password!"
            )

    return render_template("login.html")
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))




@app.route("/profile")
@login_required
def profile():

    user_id = session["user_id"]

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT user_id, full_name, email FROM users WHERE user_id = %s",
        (user_id,)
    )

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if not user:
        session.clear()
        return redirect(url_for("login"))

    return render_template("profile.html", user=user)


@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        full_name = request.form.get("fullName", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirmPassword", "")

        # Check empty fields
        if not full_name or not email or not password or not confirm_password:
            return render_template(
                "signup.html",
                error="Please fill in all fields."
            )

        # Check password match
        if password != confirm_password:
            return render_template(
                "signup.html",
                error="Passwords do not match."
            )

        # Check password length
        if len(password) < 8:
            return render_template(
                "signup.html",
                error="Password must contain at least 8 characters."
            )

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Check whether email already exists
            cursor.execute(
                "SELECT user_id FROM users WHERE email = %s",
                (email,)
            )

            existing_user = cursor.fetchone()

            if existing_user:
                return render_template(
                    "signup.html",
                    error="This email is already registered."
                )

            # Hash password
            hashed_password = generate_password_hash(password)

            # Insert new user
            cursor.execute(
                """
                INSERT INTO users (full_name, email, password)
                VALUES (%s, %s, %s)
                """,
                (full_name, email, hashed_password)
            )

            connection.commit()

            return render_template(
                "signup.html",
                success="Account created successfully! You can now log in."
            )

        finally:
            cursor.close()
            connection.close()

    return render_template("signup.html")
   
# Discovery page
@app.route("/discover")
def discover():
    return render_template("discover.html")





@app.route("/recommend", methods=["POST"])
def recommend():

    starting_location = request.form.get("startingLocation")
    budget = int(request.form.get("budget"))
    duration = request.form.get("duration")
    travel_style = request.form.get("travelStyle")

    # Convert selected duration into maximum days
    duration_limits = {
        "1-2": (1, 2),
        "3-5": (3, 5),
        "6-10": (6, 10),
        "10+": (10, 30)
    }

    if duration not in duration_limits:
        return "Invalid duration selected", 400

    min_days, max_days = duration_limits[duration]

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                d.destination_id,
                d.name,
                d.region,
                d.description,
                d.image,
                d.estimated_budget AS budget,
                d.recommended_days AS days,
                GROUP_CONCAT(
                    DISTINCT ds.travel_style SEPARATOR '||'
                ) AS styles,
                GROUP_CONCAT(
                    DISTINCT a.name SEPARATOR '||'
                ) AS highlights

            FROM destinations d

            LEFT JOIN destination_styles ds
                ON d.destination_id = ds.destination_id

            LEFT JOIN attractions a
                ON d.destination_id = a.destination_id

            GROUP BY d.destination_id
            """
        )

        destinations = cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

    recommendations = []

    for place in destinations:

        place["styles"] = (
            place["styles"].split("||")
            if place["styles"] else []
        )

        place["highlights"] = (
            place["highlights"].split("||")
            if place["highlights"] else []
        )

        if (
            place["budget"] is not None
            and place["days"] is not None
            and place["budget"] <= budget
            and min_days <= place["days"] <= max_days
            and travel_style in place["styles"]
        ):
            recommendations.append(place)

    # Sort by estimated budget
    recommendations.sort(key=lambda place: place["budget"])

    return render_template(
        "recommendations.html",
        recommendations=recommendations,
        starting_location=starting_location,
        budget=budget,
        travel_style=travel_style
    )



# Individual Destination Details Page
@app.route("/destination/<destination_name>")
def destination_details(destination_name):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch destination from MySQL
    cursor.execute(
        """
        SELECT
            destination_id,
            name,
            region,
            description,
            image,
            estimated_budget AS budget,
            recommended_days AS days,
            latitude,
            longitude
        FROM destinations
        WHERE name = %s
        """,
        (destination_name,)
    )

    place = cursor.fetchone()

    if not place:
        cursor.close()
        conn.close()
        return "Destination not found", 404

    # Fetch attractions belonging to this destination
    cursor.execute(
        """
        SELECT *
        FROM attractions
        WHERE destination_id = %s
        """,
        (place["destination_id"],)
    )

    attractions = cursor.fetchall()

    cursor.close()
    conn.close()

    # Keep compatibility with the existing HTML template
    place["highlights"] = [
        attraction["name"] for attraction in attractions
    ]

    place["styles"] = list(dict.fromkeys(
        attraction["category"]
        for attraction in attractions
        if attraction["category"]
    ))

    return render_template(
        "destination_details.html",
        place=place,
        attractions=attractions
    )


if __name__ == "__main__":
    app.run(debug=True)
