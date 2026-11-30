import os
import sqlite3
from functools import wraps

import joblib
from flask import Flask, request, jsonify, session, render_template, redirect, url_for, Response
from werkzeug.security import generate_password_hash, check_password_hash

import database as db
from preprocess import clean_text
from analysis import analyze_email
from dashboard_stats import get_dashboard_data
from report import build_report_pdf
from insights import get_top_words
from heatmap import build_heatmap
from beat_ai import public_samples, play_round

app = Flask(__name__)
# On a live website, set SECRET_KEY as an environment variable instead of writing it here.
app.secret_key = os.environ.get("SECRET_KEY", "change-me-for-local-use")

MODEL_PATH = os.path.join("model", "phishing_model.joblib")
VECTORIZER_PATH = os.path.join("model", "vectorizer.joblib")

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)

db.init_db()


def login_required(view):
    """For API routes: returns an error if nobody is logged in."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Please log in first."}), 401
        return view(*args, **kwargs)
    return wrapper


def risk_level_for(probability):
    """Turns the percentage into a risk category."""
    if probability >= 70:
        return "High risk"
    if probability >= 40:
        return "Suspicious"
    return "Low risk"


def explain_prediction(features, limit=5):
    """Lists the words that pushed the score toward phishing.

    For Logistic Regression, each word's contribution is its TF-IDF value
    multiplied by its learned weight. Positive contributions raise the risk.
    """
    feature_names = vectorizer.get_feature_names_out()
    weights = model.coef_[0]
    values = features.toarray()[0]
    contributions = values * weights

    top_indexes = contributions.argsort()[::-1][:limit]
    return [feature_names[i] for i in top_indexes if contributions[i] > 0]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/scanner")
def scanner():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("scanner.html")


@app.route("/my-history")
def history_page():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("history.html")


@app.route("/dashboard")
def dashboard_page():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html")


@app.route("/insights")
def insights_page():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("insights.html")


@app.route("/beat-ai")
def beat_ai_page():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("beat_ai.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if len(username) < 3:
        return jsonify({"error": "Username must be at least 3 characters."}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters."}), 400

    try:
        db.create_user(username, generate_password_hash(password))
    except sqlite3.IntegrityError:
        return jsonify({"error": "That username is already taken."}), 409

    return jsonify({"message": "Account created. You can log in now."}), 201


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    user = db.get_user_by_username(username)
    if user is None or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Wrong username or password."}), 401

    session["user_id"] = user["id"]
    session["username"] = user["username"]
    return jsonify({"message": "Logged in.", "username": user["username"]})


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out."})


@app.route("/predict", methods=["POST"])
@login_required
def predict():
    data = request.get_json(silent=True) or {}
    email_text = (data.get("text") or "").strip()

    if not email_text:
        return jsonify({"error": "Please paste some email text."}), 400
    cleaned = clean_text(email_text)
    if not cleaned:
        return jsonify({"error": "The text has no readable words to analyze."}), 400

    features = vectorizer.transform([cleaned])
    is_phishing = int(model.predict(features)[0]) == 1
    probability = round(float(model.predict_proba(features)[0][1]) * 100, 1)
    prediction = "Phishing" if is_phishing else "Safe"
    explanation = explain_prediction(features)

    # Save only the first 200 characters, to limit stored private content
    db.save_scan(session["user_id"], email_text[:200], prediction, probability)

    return jsonify({
        "prediction": prediction,
        "phishing_probability": probability,
        "risk_level": risk_level_for(probability),
        "explanation": explanation,
        "analysis": analyze_email(email_text),
        "heatmap": build_heatmap(email_text, vectorizer, model, features),
    })


@app.route("/history", methods=["GET"])
@login_required
def history():
    return jsonify({"scans": db.get_scans(session["user_id"])})


@app.route("/stats", methods=["GET"])
@login_required
def stats():
    return jsonify(db.get_stats(session["user_id"]))


@app.route("/api/dashboard", methods=["GET"])
@login_required
def api_dashboard():
    return jsonify(get_dashboard_data(session["user_id"]))


@app.route("/api/insights", methods=["GET"])
@login_required
def api_insights():
    return jsonify(get_top_words(model, vectorizer))


@app.route("/api/beat-ai/start", methods=["GET"])
@login_required
def api_beat_ai_start():
    return jsonify({"emails": public_samples()})


@app.route("/api/beat-ai/reveal", methods=["POST"])
@login_required
def api_beat_ai_reveal():
    data = request.get_json(silent=True) or {}
    guesses = data.get("guesses")
    if not isinstance(guesses, dict):
        guesses = {}
    return jsonify(play_round(guesses, model, vectorizer))


@app.route("/report/<int:scan_id>")
def download_report(scan_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    # Only returns the scan if it belongs to the logged-in user
    scan = db.get_scan(scan_id, session["user_id"])
    if scan is None:
        return "Report not found. It may not exist, or it belongs to another account.", 404

    pdf_bytes = build_report_pdf(scan, session["username"])
    filename = "phishing_report_" + str(scan_id) + ".pdf"
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": "attachment; filename=" + filename},
    )


if __name__ == "__main__":
    app.run(debug=True)