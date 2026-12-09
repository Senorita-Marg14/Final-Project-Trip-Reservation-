import os
import datetime
from flask import Flask, render_template, flash, url_for, redirect, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["DEBUG"] = True
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "your secret key")


#database stuff
db = SQLAlchemy(app)

#admin table 
class Admin(db.Model):
    __tablename__ = "admins"
    username = db.Column(db.Text, primary_key=True)
    password = db.Column(db.Text, nullable=False)

#reservation table 
class Reservations(db.Model):
    __tablename__ = "reservations"
    id = db.Column(db.Integer, primary_key=True)
    passengerName = db.Column(db.Text, nullable=False)
    seatRow = db.Column(db.Integer, nullable=False)
    seatColumn = db.Column(db.Integer, nullable=False)
    eTicketNumber = db.Column(db.Integer, nullable=False)
    created = db.Column(db.DateTime, nullable=False, server_default=db.func.current_timestamp())


#bus seating 
ROWS = 12
COLUMNS = 4
#cost matrix function 
def get_cost_matrix():
    cost_matrix = [[100, 75, 50, 100] for row in range(12)]
    return cost_matrix


#make a flight chart 
def get_seat_chart():
    seat_chart = []
    for row in range(ROWS):
        seat_chart.append(["0", "0", "0", "0"])

    all_reservations = Reservations.query.all()
    for reservation in all_reservations:
        seat_chart[reservation.seatRow] [reservation.seatColumn] = "X"

    return seat_chart

#get reservation code
def get_reservation_code():
    return None

#validate the user seat choice 
def validate_seat_selection():
    return None


#html routes

#reservation page
    #first name, last name, seat row, seat column 
@app.route("/reserve", methods=("GET", "POST"))
def reserve():
    if request.method == "POST":
        first_name = request.form["first_name"].strip()
        last_name = request.form["last_name"].strip()

    if first_name == "" or last_name == "":
        flash("Please enter both first and last name")
    else:
        row, column = validate_seat(request.form["row"]), request.form["column"]

        if row is not None:
            reservation_code = get_reservation_code()
#home page 
@app.route("/", methods=("GET", "POST"))
def index():
    if request.method == "POST":
        option = request.form["option"]

        if option == "admin":
            return redirect(url_for("admin_login"))
        elif option == "reserve":
            return redirect(url_for("reserve"))
        else: 
            flash("Please choose an option")

    return render_template("index.html")










if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5010)