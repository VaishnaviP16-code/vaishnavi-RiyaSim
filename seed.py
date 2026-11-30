import os
from werkzeug.security import generate_password_hash
from app import app
from models import db, User, Plan

with app.app_context():
    if User.query.filter_by(username="admin").first() is None:
        db.session.add(User(
            username="admin",
            password=generate_password_hash(os.environ["ADMIN_PASSWORD"]),
            role="admin",
        ))

    if User.query.filter_by(username="customer1").first() is None:
        db.session.add(User(
            username="customer1",
            password=generate_password_hash(os.environ["CUSTOMER_PASSWORD"]),
            role="customer",
        ))

    if Plan.query.first() is None:
        db.session.add(Plan(name="Basic", price=10.0, data_gb=5, validity_days=30))
        db.session.add(Plan(name="Standard", price=20.0, data_gb=20, validity_days=30))
        db.session.add(Plan(name="Premium", price=35.0, data_gb=50, validity_days=30))

    db.session.commit()
    print("Database seeded")