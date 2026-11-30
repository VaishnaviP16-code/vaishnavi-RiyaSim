import random
from flask import Blueprint, render_template, request, redirect, session, flash, abort
from models import db, Sim, Plan
from middleware.auth import login_required, forbidden

sims = Blueprint("sims", __name__)


@sims.route("/sims")
@login_required
def list_sims():
    if session.get("role") == "admin":
        all_sims = Sim.query.all()
    else:
        all_sims = Sim.query.filter_by(user_id=session.get("user_id")).all()
    return render_template("sims.html", sims=all_sims)


@sims.route("/sims/request", methods=["GET", "POST"])
@login_required
def request_sim():
    if request.method == "POST":
        plan = Plan.query.filter_by(id=request.form["plan_id"]).first()
        if plan is None:
            flash("Please choose a valid plan")
            return render_template("sim_request.html", plans=Plan.query.all())

        number = "08" + str(random.randint(10000000, 99999999))
        sim = Sim(
            phone_number=number,
            status="pending",
            user_id=session.get("user_id"),
            plan_id=plan.id,
        )
        db.session.add(sim)
        db.session.commit()
        return redirect("/sims")

    return render_template("sim_request.html", plans=Plan.query.all())


@sims.route("/sims/<int:sim_id>")
@login_required
def sim_detail(sim_id):
    sim = Sim.query.get_or_404(sim_id)
    # Only the owner or an admin may view a SIM
    if session.get("role") != "admin" and sim.user_id != session.get("user_id"):
        return forbidden()
    return render_template("sim_detail.html", sim=sim)


@sims.route("/sims/<int:sim_id>/<action>")
@login_required
def change_status(sim_id, action):
    sim = Sim.query.get_or_404(sim_id)
    is_admin = session.get("role") == "admin"
    is_owner = sim.user_id == session.get("user_id")

    # Only admins can approve, reject or delete; owners (or admins) can cancel
    if action in ("approve", "reject", "delete") and not is_admin:
        return forbidden()
    if action == "cancel" and not (is_owner or is_admin):
        return forbidden()

    if action == "approve":
        sim.status = "active"
    elif action == "reject":
        sim.status = "rejected"
    elif action == "cancel":
        sim.status = "cancelled"
    elif action == "delete":
        db.session.delete(sim)
    else:
        abort(404)

    db.session.commit()
    return redirect("/sims")