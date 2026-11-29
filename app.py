from flask import Flask, render_template
from models import db
from routes.auth import auth
from routes.plans import plans
from routes.sims import sims

app = Flask(__name__)

# WEAK (on purpose): hard-coded secret key, to be fixed later
app.config["SECRET_KEY"] = "riya123"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///riya.db"

db.init_app(app)
app.register_blueprint(auth)
app.register_blueprint(plans)
app.register_blueprint(sims)

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


if __name__ == "__main__":
    app.run(debug=True)