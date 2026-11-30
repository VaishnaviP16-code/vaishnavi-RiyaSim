from flask import Blueprint, render_template, request, redirect, session, flash
from sqlalchemy import text
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User
from middleware.validators import check_password_strength, check_username

auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        error = check_username(username)
        if error:
            flash(error)
            return render_template("register.html")

        if User.query.filter_by(username=username).first():
            flash("That username is already taken")
            return render_template("register.html")

        problems = check_password_strength(password)
        if problems:
            flash("Password needs: " + ", ".join(problems))
            return render_template("register.html")

        user = User(username=username, password=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        return redirect("/login")

    return render_template("register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # WEAK (fixed later): query is still built by joining strings
        query = f"SELECT id, username, role, password FROM user WHERE username = '{username}'"
        result = db.session.execute(text(query)).fetchone()

        if result and check_password_hash(result[3], password):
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