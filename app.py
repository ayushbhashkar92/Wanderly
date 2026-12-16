
from flask import Flask, render_template, request

app = Flask(__name__)

# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Discovery page
@app.route("/discover")
def discover():
    return render_template("discover.html")


# Sample destination database

destinations = [
    {
        "name": "Manali",
        "region": "Himachal Pradesh",
        "budget": 8500,
        "days": 4,
        "styles": ["Adventure", "Nature", "Road Trip"],
        "interests": ["trekking", "mountains", "snow"],
        "image": "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1000&q=85",
        "highlights": ["Mountain views", "Trekking", "Snow adventures"]
    },
    {
        "name": "Rishikesh",
        "region": "Uttarakhand",
        "budget": 4500,
        "days": 3,
        "styles": ["Adventure", "Relaxation", "Nature"],
        "interests": ["rafting", "river", "yoga"],
        "image": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1000&q=85",
        "highlights": ["River rafting", "Ganga ghats", "Yoga"]
    },
    {
        "name": "Jaipur",
        "region": "Rajasthan",
        "budget": 7000,
        "days": 3,
        "styles": ["Culture", "Relaxation"],
        "interests": ["forts", "heritage", "culture"],
        "image": "https://images.unsplash.com/photo-1599661046827-dacff0c0f09a?auto=format&fit=crop&w=1000&q=85",
        "highlights": ["Historic forts", "Palaces", "Local markets"]
    },
    {
        "name": "Kasol",
        "region": "Himachal Pradesh",
        "budget": 6000,
        "days": 4,
        "styles": ["Adventure", "Nature"],
        "interests": ["trekking", "mountains", "nature"],
        "image": "https://images.unsplash.com/photo-1519681393784-d120267933ba?auto=format&fit=crop&w=1000&q=85",
        "highlights": ["Parvati Valley", "Nature walks", "Mountain cafés"]
    },
    {
        "name": "Goa",
        "region": "Goa",
        "budget": 12000,
        "days": 5,
        "styles": ["Relaxation", "Adventure"],
        "interests": ["beaches", "water sports", "nightlife"],
        "image": "https://images.unsplash.com/photo-1519046904884-53103b34b206?auto=format&fit=crop&w=1000&q=85",
        "highlights": ["Beaches", "Water sports", "Coastal sunsets"]
    }
]



# Destination recommendation route
@app.route("/recommend", methods=["POST"])
def recommend():

    starting_location = request.form.get("startingLocation")
    budget = int(request.form.get("budget"))
    duration = request.form.get("duration")
    travel_style = request.form.get("travelStyle")
    interests = request.form.get("interests", "").lower()

    # Convert selected duration into maximum days
    duration_limits = {
        "1-2": (1, 2),
        "3-5": (3, 5),
        "6-10": (6, 10),
        "10+": (10, 30)
    }

    min_days, max_days = duration_limits[duration]

    recommendations = []

    for place in destinations:

        if (
            place["budget"] <= budget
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


if __name__ == "__main__":
    app.run(debug=True)
