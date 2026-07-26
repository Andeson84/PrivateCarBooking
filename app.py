from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# Local development database.
# We will replace this with Amazon RDS MySQL later.
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///booking_system.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Customer database table
class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    password = db.Column(db.String(255), nullable=False)


# Booking database table
class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    pickup_location = db.Column(db.String(255), nullable=False)
    destination = db.Column(db.String(255), nullable=False)
    booking_date = db.Column(db.String(20), nullable=False)
    booking_time = db.Column(db.String(20), nullable=False)
    vehicle_type = db.Column(db.String(50), nullable=False)
    special_request = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), default="Pending")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if password != confirm_password:
            message = "Passwords do not match."

        elif Customer.query.filter_by(email=email).first():
            message = "This email address is already registered."

        else:
            hashed_password = generate_password_hash(password)

            new_customer = Customer(
                full_name=full_name,
                email=email,
                phone=phone,
                password=hashed_password
            )

            db.session.add(new_customer)
            db.session.commit()

            return redirect(url_for("login"))

    return render_template("register.html", message=message)


@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        customer = Customer.query.filter_by(email=email).first()

        if customer and check_password_hash(customer.password, password):
            return f"Login successful. Welcome, {customer.full_name}!"

        message = "Incorrect email address or password."

    return render_template("login.html", message=message)


@app.route("/booking", methods=["GET", "POST"])
def booking():
    if request.method == "POST":
        new_booking = Booking(
            customer_name=request.form.get("customer_name", "").strip(),
            phone_number=request.form.get("phone_number", "").strip(),
            email=request.form.get("email", "").strip().lower(),
            pickup_location=request.form.get("pickup_location", "").strip(),
            destination=request.form.get("destination", "").strip(),
            booking_date=request.form.get("booking_date", ""),
            booking_time=request.form.get("booking_time", ""),
            vehicle_type=request.form.get("vehicle_type", ""),
            special_request=request.form.get("special_request", "").strip()
        )

        db.session.add(new_booking)
        db.session.commit()

        return redirect(url_for("booking_success"))

    return render_template("booking.html")


@app.route("/booking-success")
def booking_success():
    return render_template("booking_success.html")


@app.route("/admin")
def admin():
    bookings = Booking.query.order_by(Booking.id.desc()).all()
    return render_template("admin.html", bookings=bookings)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)