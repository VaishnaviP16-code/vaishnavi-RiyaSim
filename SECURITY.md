# Security Vulnerabilities and Fixes - RIYA SIM

This document explains the weaknesses in the first version of RIYA SIM (baseline) and how I fixed each one on the main branch.

- The weak version is kept on the branch vulnerable-baseline.
- The secure version is on main. Each fix was committed one by one, so the commit history shows my activity.

---

## 1. Hard-coded secret key

**Vulnerability**

```python
# BEFORE - Secret key written directly in the code.
app.config["SECRET_KEY"] = "riya123"
```

**Fix**

```python
# AFTER - Secret key loaded from a private .env file.
load_dotenv()
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
```
---

## 2. Weak session cookies

**Vulnerability**

```python
# BEFORE - No security settings for session cookies.
app.config["SECRET_KEY"] = "riya123"
```

**Fix**

```python
# AFTER - Secure session cookie settings, marks the session as permanent when the user logs in.
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Strict"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)
app.config["SESSION_COOKIE_SECURE"] = True
```

```python
session.permanent = True
```

---

## 3. Debug mode and error pages

**Vulnerability**

```python
# BEFORE - Debug mode enabled, technical details may be exposed when an error occurs.
app.run(debug=True)
```

---

**Fix**

```python
# AFTER - Debug mode disabled, custom error pages, technical errors are stored in app.log.
app.run(debug=False)

# Custom 404 error page.
@app.errorhandler(404)
def not_found(error):
    return render_template(
        "error.html",
        code=404,
        message="Page not found"
    ), 404

# Custom 500 error page.
@app.errorhandler(500)
def server_error(error):
    return render_template(
        "error.html",
        code=500,
        message="Something went wrong. Please try again later."
    ), 500
```

---

## 4. Plain-text passwords and no password rules

**Vulnerability**

```python
# BEFORE - Password stored as plain text.
user = User(username=username, password=password)
```

**Fix**

```python
# AFTER - Password is hashed using Werkzeug, the original password is not stored in the database.
user = User(username=username, password=generate_password_hash(password))
...
if user and check_password_hash(user.password, password):
```

```python
# AFTER - Check password strength before registration, it must meet the required security rules.
def check_password_strength(password):
    problems = []
    if len(password) < 12:
        problems.append("at least 12 characters")
    if not re.search(r"[A-Z]", password):
        problems.append("an uppercase letter")
    ...
    return problems
```

---

## 5. No input validation

**Vulnerability**

```python
# BEFORE - User input accepted directly from the form, no checks performed.
username = request.form["username"]
...
plan_id=request.form["plan_id"]
```

**Fix** 

```python
# AFTER - Check the username before accepting it, only letters, numbers and underscores are allowed, Invalid data is rejected.
def check_username(username):
    if not re.fullmatch(r"[A-Za-z0-9_]{3,30}", username):
        return "Username must be 3-30 characters: letters, numbers or underscore only"
    return None
```

---

## 6. SQL injection

**Vulnerability**

```python
# BEFORE - User input directly added to the SQL query.
query = f"SELECT id, username, role FROM user WHERE username = '{username}' AND password = '{password}'"
result = db.session.execute(text(query)).fetchone()
```

**Fix**

```python
# AFTER - SQLAlchemy ORM used to safely find the user, input is treated as data, not as an SQL command.
user = User.query.filter_by(username=username).first()

if user and check_password_hash(user.password, password):
    ...
flash("Invalid username or password")
```

---

## 7. Cross-site scripting (XSS)

**Vulnerability**

```html
<!-- BEFORE - |safe displays the username as raw HTML. -->
<p>Username: {{ session["username"]|safe }}</p>
```

**Fix**

```html
<!-- AFTER - Removed the |safe filter, jinja2 automatically escapes the displayed text.  -->
<p>Username: {{ session["username"] }}</p>
```

---

## 8. Broken access control and IDOR

**Vulnerability**

```python
# BEFORE - No admin permission check, no SIM ownership check.
@plans.route("/plans/add", methods=["GET", "POST"])
def add_plan():
    ...

@sims.route("/sims/<int:sim_id>")
def sim_detail(sim_id):
    # WEAK: any logged-in user can open any SIM by changing the number
    sim = Sim.query.get_or_404(sim_id)
```

**Fix**

```python
# AFTER - Check whether the logged-in user is an admin, check SIM ownership before displaying details.
def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        if session.get("role") != "admin":
            return forbidden()
        return view(*args, **kwargs)
    return wrapped
```

```python
@sims.route("/sims/<int:sim_id>")
@login_required
def sim_detail(sim_id):
    sim = Sim.query.get_or_404(sim_id)
    if session.get("role") != "admin" and sim.user_id != session.get("user_id"):
        return forbidden()
```

---

## 9. No HTTPS

**Vulnerability**

```python
# BEFORE - Application running on normal HTTP on port 5000.
app.run(debug=True)
```

**Fix**

```python
# AFTER - Application runs using HTTPS on port 5443, SSL self-signed certificate and private key are used to secure communication.
app.run(
    debug=False,
    port=5443,
    ssl_context=("certificates/cert.pem", "certificates/key.pem"),
)
```