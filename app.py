from flask import Flask, render_template
from models import db

app = Flask(__name__)

# WEAK (on purpose): hard-coded secret key, to be fixed later
app.config["SECRET_KEY"] = "riya123"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///riya.db"

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("home.html")


if __name__ == "__main__":
    app.run(debug=True)