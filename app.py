import os
import datetime
from flask import Flask, render_template, flash, url_for, redirect, request, session 
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["DEBUG"] = True
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "your secret key")

basedir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(basedir, "reservations.db")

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
    eTicketNumber = db.Column(db.Text, nullable=False)
    created = db.Column(db.DateTime, nullable=False, server_default=db.func.current_timestamp())


#seating chart rows/columsn
ROWS = 12
COLUMNS = 4

#cost matrix function 
def get_cost_matrix():
    cost_matrix = [[100, 75, 50, 100] for row in range(12)]
    return cost_matrix


#make a seating chart 
def get_seat_chart():
    seat_chart = []
    for row in range(ROWS):
        seat_chart.append(["0", "0", "0", "0"])

    all_reservations = Reservations.query.all()
    for reservation in all_reservations:
        seat_chart[reservation.seatRow] [reservation.seatColumn] = "X"

    return seat_chart

#get reservation code
def create_reservation_code(first_name):
    secret_code = "INFOTC4320"
    reservation_code = ""

    for i in range(len(first_name)):
        reservation_code += first_name[i]
        if i < len(secret_code):
            reservation_code += secret_code[i]
    reservation_code += secret_code[len(first_name):]
    return reservation_code

#get the total price of the reservations
def get_total():
    cost = get_cost_matrix()
    total = 0

    all_reservations = Reservations.query.all()
    for reservation in all_reservations:
        total = total + cost[reservation.seatRow][reservation.seatColumn]

    return total

#validate the user seat choice 
def validate_seat_selection(user_row, user_column):
    if user_row == "" or user_column == "":
        flash("You must choose a seat and a row")
        return None, None
    row = int(user_row) -1
    column = int(user_column) -1

    if row < 0 or row >= ROWS or column < 0 or column >= COLUMNS:
        flash("You must choose a valid seat")
        return None, None

    seat_unavailable = Reservations.query.filter_by(seatRow=row, seatColumn=column).first()
    if seat_unavailable:
        flash("The selected seat is already taken. Please choose another")
        return None, None

    return row, column

#HTML ROUTES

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

#reservation route 
    #first name, last name, seat row, seat column, 
@app.route("/reserve", methods=("GET", "POST"))
def reserve():
    if request.method == "POST":
        first_name = request.form["first_name"].strip()
        last_name = request.form["last_name"].strip()

        if first_name == "" or last_name == "":
            flash("You must enter a first and last name for the reservation")
        else:
            row, column = validate_seat_selection(request.form["row"], request.form["column"])

            if row is not None:
                reservation_code = create_reservation_code(first_name)

                new_reservation = Reservations(passengerName=first_name + " " + last_name, seatRow = row, seatColumn=column, eTicketNumber=reservation_code)
                db.session.add(new_reservation)
                db.session.commit()

                flash(f"A reservation has been made for {first_name} {last_name}, your reservation code is: {reservation_code}")
    return render_template("reservation.html", seating_chart=get_seat_chart(), cost_matrix=get_cost_matrix(), rows=ROWS, columns=COLUMNS)




#admin login route
    #username, password
@app.route("/admin/login", methods=("GET", "POST"))
def admin_login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        admin_account = Admin.query.filter_by(username=username).first()

        if admin_account and admin_account.password == password:
            session["admin"] = admin_account.username
            return redirect(url_for("admin"))
        else:
            flash("Login with an authorized admin account")
    return render_template("admin_login.html")

#admin page details 
@app.route("/admin")
def admin():
    if "admin" not in session:
        flash("You must be logged in as an adminstrator to access this page")
        return redirect(url_for("admin_login"))

    all_reservations = Reservations.query.all()
    return render_template("admin.html", seating_chart=get_seat_chart(), total_sales=get_total(), reservations=all_reservations)

#delete button on the admin page
@app.route("/admin/delete/<int:reservation_id>", methods=("POST",))
def admin_delete_reservation(reservation_id):
    if "admin" not in session:
        flash("You must be logged in as an admin to delete a reservation")
        return redirect(url_for("admin_login"))

    reservation = Reservations.query.filter_by(id=reservation_id).first()
    if reservation:
        name = reservation.passengerName
        db.session.delete(reservation)
        db.session.commit()
        flash(f"Deleted Reservation under the name {reservation.passengerName}")

    return redirect(url_for("admin"))

#admin page logout 
@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    flash("Logout Successful")
    return redirect(url_for("index"))

#Main function to run 
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5010)