# Security Improvements - RIYA SIM

This file explains the weaknesses in the first version of RIYA SIM (the "baseline") and how I fixed each one on the `main` branch.

- The weak version is kept on the branch `vulnerable-baseline` and the tag `v0-vulnerable-baseline`, so the "before" can always be run and checked.
- The secure version is on `main`. Each fix was committed separately, so the commit history shows the order I worked in.


---

## 1. Hard-coded secret key

**Risk:** The secret key signs the login session. If it is written in the code (and the code is on GitHub), anyone can read it and forge a session.

**Vulnerability (baseline):**

```python
app.config["SECRET_KEY"] = "riya123"
```

**Fix (main):**

```python
load_dotenv()
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
```

The real value lives in a `.env` file that is listed in `.gitignore`. `.env.example` shows which settings are needed without revealing real values. If the setting is missing, the app refuses to start instead of falling back to a weak key.

---

## 2. Weak session cookies

**Risk:** Without extra settings, scripts in the browser can read the session cookie, it can be sent from other websites, it can travel over plain HTTP, and a login never expires.

**Vulnerability (baseline):** no cookie settings at all.

**Fix (main):**

```python
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Strict"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)
app.config["SESSION_COOKIE_SECURE"] = True
```

and in the login route:

```python
session.permanent = True
```

`HttpOnly` hides the cookie from scripts, `SameSite=Strict` stops other sites from sending it, `Secure` keeps it to HTTPS, and the lifetime logs the user out after 30 minutes.

---

## 3. Debug mode and detailed error pages

**Risk:** In debug mode, a crash shows the source code, file paths and an interactive debugger to anyone using the site.

**Vulnerability (baseline):**

```python
app.run(debug=True)
```

**Fix (main):**

```python
app.run(debug=False, ...)
```

and custom error pages in `middleware/errors.py`:

```python
@app.errorhandler(404)
def not_found(error):
    return render_template("error.html", code=404, message="Page not found"), 404

@app.errorhandler(500)
def server_error(error):
    return render_template("error.html", code=500, message="Something went wrong. Please try again later."), 500
```

Users see a short, safe message. The technical details are written to `app.log`, which is not uploaded to GitHub.

---

## 4. Plain-text passwords and no password rules

**Risk:** If the database is stolen, every password can be read. Weak passwords such as `123` are also accepted.

**Vulnerability (baseline):**

```python
user = User(username=username, password=password)
```

**Fix (main):**

```python
user = User(username=username, password=generate_password_hash(password))
...
if user and check_password_hash(user.password, password):
```

Werkzeug's `generate_password_hash` uses scrypt with a random salt for every password, so the stored value cannot be turned back into the password. I chose the library that comes with Flask so that no extra compiled packages were needed.

The password rule in `middleware/validators.py` asks for at least 12 characters, an uppercase letter, a lowercase letter, a number and a symbol:

```python
def check_password_strength(password):
    problems = []
    if len(password) < 12:
        problems.append("at least 12 characters")
    if not re.search(r"[A-Z]", password):
        problems.append("an uppercase letter")
    ...
    return problems
```

The demo accounts created by `seed.py` also use hashed passwords, taken from `.env`, so no default passwords are stored in the code.

---

## 5. No input validation

**Risk:** Accepting whatever is typed can cause crashes, bad data and a way in for other attacks.

**Vulnerability (baseline):**

```python
username = request.form["username"]
...
plan_id=request.form["plan_id"]
```

**Fix (main):** Each field is checked on the server with an allow-list before it is used. For example, usernames:

```python
def check_username(username):
    if not re.fullmatch(r"[A-Za-z0-9_]{3,30}", username):
        return "Username must be 3-30 characters: letters, numbers or underscore only"
    return None
```

Plan name, price, data and validity are converted to numbers and checked against sensible ranges (`check_plan_fields`), duplicate usernames get a friendly message, and a SIM request is only accepted if the chosen plan really exists.

---

## 6. SQL injection in login

**Risk:** The typed username was pasted into the SQL text, so an attacker could type SQL code (for example `' OR '1'='1' --`) and log in without a password.

**Vulnerability (baseline):**

```python
query = f"SELECT id, username, role FROM user WHERE username = '{username}' AND password = '{password}'"
result = db.session.execute(text(query)).fetchone()
```

**Fix (main):**

```python
user = User.query.filter_by(username=username).first()

if user and check_password_hash(user.password, password):
    ...
flash("Invalid username or password")
```

The ORM sends the typed text to the database as data, never as part of the command. A wrong username and a wrong password give the same message, so the form does not reveal which usernames exist.

---

## 7. Cross-site scripting (XSS)

**Risk:** If text typed by a user is shown as raw HTML, a script hidden in it would run in other people's browsers.

**Vulnerability (baseline):**

```html
<p>Username: {{ session["username"]|safe }}</p>
```

**Fix (main):**

```html
<p>Username: {{ session["username"] }}</p>
```

Flask's template engine (Jinja2) escapes text automatically. Removing `|safe` turns the protection back on. Together with the username check in section 5, there are two layers of defence: bad characters are refused at the door, and anything stored is escaped when displayed.

---

## 8. Broken access control and IDOR

**Risk:** In the baseline the buttons were only hidden from customers, but the server did not check anything. Any visitor could open admin pages by typing the address, and any logged-in user could view another customer's SIM by changing the number in the address (an insecure direct object reference).

**Vulnerability (baseline):**

```python
@plans.route("/plans/add", methods=["GET", "POST"])
def add_plan():
    ...

@sims.route("/sims/<int:sim_id>")
def sim_detail(sim_id):
    # WEAK: any logged-in user can open any SIM by changing the number
    sim = Sim.query.get_or_404(sim_id)
```

**Fix (main):** two small checks in `middleware/auth.py`:

```python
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

used on the admin routes, and an ownership check on SIMs:

```python
@sims.route("/sims/<int:sim_id>")
@login_required
def sim_detail(sim_id):
    sim = Sim.query.get_or_404(sim_id)
    if session.get("role") != "admin" and sim.user_id != session.get("user_id"):
        return forbidden()
```

Only admins can add, edit or delete plans and approve, reject or delete SIMs. A customer can only see and cancel their own SIMs. The role is stored in the session, which is signed with the secret key, so users cannot change it.

---

## 9. No HTTPS

**Risk:** Over plain HTTP, passwords and cookies travel as readable text and can be read by anyone on the same network.

**Vulnerability (baseline):**

```python
app.run(debug=True)   # plain HTTP on port 5000
```

**Fix (main):**

```python
app.run(
    debug=False,
    port=5443,
    ssl_context=("certificates/cert.pem", "certificates/key.pem"),
)
```

The app now runs at `https://127.0.0.1:5443`. The certificate is self-signed, so browsers show a warning; a real deployment would use a certificate from a trusted authority. The `certificates/` folder is in `.gitignore` so the private key is never uploaded.






