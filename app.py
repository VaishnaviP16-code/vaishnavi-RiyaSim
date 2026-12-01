from middleware.errors import register_error_handlers
from middleware.auth import login_required
from datetime import timedelta
import os
from dotenv import load_dotenv
from flask import Flask, render_template
from models import db
from routes.auth import auth
from routes.plans import plans
from routes.sims import sims
load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///riya.db")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Strict"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)
app.config["SESSION_COOKIE_SECURE"] = True

db.init_app(app)
app.register_blueprint(auth)
app.register_blueprint(plans)
app.register_blueprint(sims)
register_error_handlers(app)

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


if __name__ == "__main__":
    app.run(
        debug=False,
        port=5443,
        ssl_context=("certificates/cert.pem", "certificates/key.pem"),
    )