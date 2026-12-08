import os
import datetime
from flask import Flask, render_template, flash, url_for, redirect 
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["DEBUG"] = True
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "your secret key")


#database stuff
db = SQLAlchemy(app)

#admin table 
class Admin(db.Model):
    __tablename_ = "admins"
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


#cost matrix function 
def get_cost_matrix():
    cost_matrix = [[100, 75, 50, 100] for row in range(12)]
    return cost_matrix









if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5010)