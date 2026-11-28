from flask import Blueprint, render_template, request, redirect
from models import db, Plan

plans = Blueprint("plans", __name__)


@plans.route("/plans")
def list_plans():
    all_plans = Plan.query.all()
    return render_template("plans.html", plans=all_plans)


@plans.route("/plans/add", methods=["GET", "POST"])
def add_plan():
    if request.method == "POST":
        plan = Plan(
            name=request.form["name"],
            price=request.form["price"],
            data_gb=request.form["data_gb"],
            validity_days=request.form["validity_days"],
        )
        db.session.add(plan)
        db.session.commit()
        return redirect("/plans")

    return render_template("plan_form.html", plan=None)


@plans.route("/plans/edit/<int:plan_id>", methods=["GET", "POST"])
def edit_plan(plan_id):
    plan = Plan.query.get_or_404(plan_id)

    if request.method == "POST":
        plan.name = request.form["name"]
        plan.price = request.form["price"]
        plan.data_gb = request.form["data_gb"]
        plan.validity_days = request.form["validity_days"]
        db.session.commit()
        return redirect("/plans")

    return render_template("plan_form.html", plan=plan)


@plans.route("/plans/delete/<int:plan_id>")
def delete_plan(plan_id):
    plan = Plan.query.get_or_404(plan_id)
    db.session.delete(plan)
    db.session.commit()
    return redirect("/plans")