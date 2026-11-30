from flask import Blueprint, render_template, request, redirect, session
from sqlalchemy import text
from models import db, User

auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # WEAK: no validation, password saved as plain text
        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()
        return redirect("/login")

    return render_template("register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # WEAK: query built by joining strings, open to SQL injection
        query = f"SELECT id, username, role FROM user WHERE username = '{username}' AND password = '{password}'"
        result = db.session.execute(text(query)).fetchone()

        if result:
            session.permanent = True
            session["user_id"] = result[0]
            session["username"] = result[1]
            session["role"] = result[2]
            return redirect("/dashboard")
        return "Invalid username or password"

    return render_template("login.html")


@auth.route("/logout")
def logout():
    session.clear()
    return redirect("/")