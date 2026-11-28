from flask import Blueprint, render_template
from models import Plan

plans = Blueprint("plans", __name__)


@plans.route("/plans")
def list_plans():
    all_plans = Plan.query.all()
    return render_template("plans.html", plans=all_plans)