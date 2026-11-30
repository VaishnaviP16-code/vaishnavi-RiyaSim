import random
from flask import Blueprint, render_template, request, redirect, session, flash
from models import db, Sim, Plan

sims = Blueprint("sims", __name__)


@sims.route("/sims")
def list_sims():
    if session.get("role") == "admin":
        all_sims = Sim.query.all()
    else:
        all_sims = Sim.query.filter_by(user_id=session.get("user_id")).all()
    return render_template("sims.html", sims=all_sims)


@sims.route("/sims/request", methods=["GET", "POST"])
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
def sim_detail(sim_id):
    # WEAK: any logged-in user can open any SIM by changing the number
    sim = Sim.query.get_or_404(sim_id)
    return render_template("sim_detail.html", sim=sim)


@sims.route("/sims/<int:sim_id>/<action>")
def change_status(sim_id, action):
    # WEAK: no ownership or admin check, and it works from a plain link
    sim = Sim.query.get_or_404(sim_id)
    if action == "approve":
        sim.status = "active"
    elif action == "reject":
        sim.status = "rejected"
    elif action == "cancel":
        sim.status = "cancelled"
    elif action == "delete":
        db.session.delete(sim)
    db.session.commit()
    return redirect("/sims")