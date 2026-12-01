import os

# Settings for testing, set before the app loads
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["DATABASE_URL"] = "sqlite://"

import pytest
from werkzeug.security import generate_password_hash
from app import app as flask_app
from models import db, User, Plan


@pytest.fixture
def client():
    flask_app.config["TESTING"] = True
    flask_app.config["SESSION_COOKIE_SECURE"] = False

    with flask_app.app_context():
        db.drop_all()
        db.create_all()
        db.session.add(User(username="admin", password=generate_password_hash("Admin-Pass-123!"), role="admin"))
        db.session.add(User(username="customer1", password=generate_password_hash("Customer1-Pass-123!"), role="customer"))
        db.session.add(User(username="customer2", password=generate_password_hash("Customer2-Pass-123!"), role="customer"))
        db.session.add(Plan(name="Basic", price=10.0, data_gb=5, validity_days=30))
        db.session.commit()

    return flask_app.test_client()