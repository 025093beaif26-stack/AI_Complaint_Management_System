from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from ai_engine import analyze_complaint
from functools import wraps

app = Flask(__name__)
app.secret_key = "complaint_system_secret"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///complaints.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))
    role = db.Column(db.String(20), default="user")


class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    message = db.Column(db.Text)
    category = db.Column(db.String(50))
    sentiment = db.Column(db.String(50))
    priority = db.Column(db.String(50))
    status = db.Column(db.String(50), default="Pending")
    date = db.Column(db.DateTime, default=datetime.utcnow)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        if User.query.filter_by(email=email).first():
            return "Email already registered!"

        user = User(
            name=name,
            email=email,
            password=generate_password_hash(password)
        )

        db.session.add(user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["role"] = user.role

            if user.role == "admin":
                return redirect(url_for("dashboard"))

            return redirect(url_for("submit_complaint"))

        return "Invalid email or password!"

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/submit", methods=["GET", "POST"])
def submit_complaint():
    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        message = request.form["message"]

        result = analyze_complaint(message)

        complaint = Complaint(
            name=name,
            email=email,
            message=message,
            category=result["category"],
            sentiment=result["sentiment"],
            priority=result["priority"]
        )

        db.session.add(complaint)
        db.session.commit()

        return redirect(url_for("track_complaint"))

    return render_template("submit_complaint.html")


@app.route("/dashboard")
def dashboard():
    if session.get("role") != "admin":
        return redirect(url_for("login"))

    complaints = Complaint.query.all()

    return render_template(
        "dashboard.html",
        complaints=complaints
    )


@app.route("/track")
def track_complaint():
    complaints = Complaint.query.all()

    return render_template(
        "track_complaint.html",
        complaints=complaints
    )


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        admin = User.query.filter_by(
            email="admin@example.com"
        ).first()

        if not admin:
            admin = User(
                name="Admin",
                email="admin@example.com",
                password=generate_password_hash("Admin123!"),
                role="admin"
            )

            db.session.add(admin)
            db.session.commit()

    app.run(debug=True)