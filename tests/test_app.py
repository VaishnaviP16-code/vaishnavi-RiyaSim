from app import app
from models import User

PASSWORDS = {
    "admin": "Admin-Pass-123!",
    "customer1": "Customer1-Pass-123!",
    "customer2": "Customer2-Pass-123!",
}


def login(client, username, password=None):
    password = password or PASSWORDS[username]
    return client.post(
        "/login",
        data={"username": username, "password": password},
        follow_redirects=True,
    )


# -------Functional tests ----------

def test_login_with_correct_password(client):
    response = login(client, "admin")
    assert response.status_code == 200
    assert b"Logout" in response.data


def test_admin_can_add_plan(client):
    login(client, "admin")
    client.post("/plans/add", data={
        "name": "Premium Plus", "price": "25", "data_gb": "30", "validity_days": "30",
    })
    response = client.get("/plans")
    assert b"Premium Plus" in response.data


def test_customer_can_request_sim(client):
    login(client, "customer1")
    client.post("/sims/request", data={"plan_id": "1"})
    response = client.get("/sims")
    assert b"pending" in response.data


# ----Security feature 1: password security ----------

def test_weak_password_is_rejected(client):
    response = client.post("/register", data={"username": "weakuser", "password": "abc123"})
    assert b"Password needs" in response.data


def test_password_is_stored_hashed(client):
    with app.app_context():
        user = User.query.filter_by(username="admin").first()
        assert user.password != PASSWORDS["admin"]
        assert len(user.password) > 50


# ----Security feature 2: access control ----------

def test_customer_cannot_open_admin_page(client):
    login(client, "customer1")
    response = client.get("/plans/add")
    assert response.status_code == 403


def test_customer_cannot_view_another_customers_sim(client):
    login(client, "customer1")
    client.post("/sims/request", data={"plan_id": "1"})
    client.get("/logout")

    login(client, "customer2")
    response = client.get("/sims/1")
    assert response.status_code == 403


# ---Security feature 3: SQL injection ----------

def test_sql_injection_login_fails(client):
    response = login(client, "' OR '1'='1", "anything")
    assert b"Invalid username or password" in response.data
    assert b"Logout" not in response.data