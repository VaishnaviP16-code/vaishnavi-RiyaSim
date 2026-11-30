from flask import Blueprint, render_template, request, redirect, flash
from models import db, Plan
from middleware.validators import check_plan_fields
from middleware.auth import admin_required

plans = Blueprint("plans", __name__)


@plans.route("/plans")
def list_plans():
    all_plans = Plan.query.all()
    return render_template("plans.html", plans=all_plans)


@plans.route("/plans/add", methods=["GET", "POST"])
@admin_required
def add_plan():
    if request.method == "POST":
        error, values = check_plan_fields(
            request.form["name"],
            request.form["price"],
            request.form["data_gb"],
            request.form["validity_days"],
        )
        if error:
            flash(error)
            return render_template("plan_form.html", plan=None)

        name, price, data_gb, validity_days = values
        plan = Plan(name=name, price=price, data_gb=data_gb, validity_days=validity_days)
        db.session.add(plan)
        db.session.commit()
        return redirect("/plans")

    return render_template("plan_form.html", plan=None)


@plans.route("/plans/edit/<int:plan_id>", methods=["GET", "POST"])
@admin_required
def edit_plan(plan_id):
    plan = Plan.query.get_or_404(plan_id)

    if request.method == "POST":
        error, values = check_plan_fields(
            request.form["name"],
            request.form["price"],
            request.form["data_gb"],
            request.form["validity_days"],
        )
        if error:
            flash(error)
            return render_template("plan_form.html", plan=plan)

        plan.name, plan.price, plan.data_gb, plan.validity_days = values
        db.session.commit()
        return redirect("/plans")

    return render_template("plan_form.html", plan=plan)


@plans.route("/plans/delete/<int:plan_id>")
@admin_required
def delete_plan(plan_id):
    plan = Plan.query.get_or_404(plan_id)
    db.session.delete(plan)
    db.session.commit()
    return redirect("/plans")