from functools import wraps
from flask import session, redirect, render_template


def forbidden():
    return render_template("error.html", code=403, message="You do not have permission to do that."), 403


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        if session.get("role") != "admin":
            return forbidden()
        return view(*args, **kwargs)
    return wrapped