# RIYA SIM - Secure SIM Card Management Web Application

**Author:** [Your full name] | **Student ID:** [Your student ID]

**Video demo:** [paste your unlisted YouTube link here]

## Project title and overview

RIYA SIM is a small web application where customers can browse mobile plans and request SIM cards, and an administrator can manage plans and approve or reject SIM requests.

I built it as an individual project to show how a web application can be designed and developed with security in mind. The first version was deliberately weak. I then fixed each weakness one by one and documented every fix. Its main security focus is password handling, access control and protection against injection attacks.

- **Secure version:** branch `main`
- **Weak "before" version:** branch `vulnerable-baseline` (also the tag `v0-vulnerable-baseline`)

## Features and security objectives

**Features**

- User registration, login and logout
- Two roles: **customer** and **admin**
- Plans: everyone can view; admins can add, edit and delete (full CRUD)
- SIM cards: customers request a SIM, view their own SIMs and cancel them; admins can view all SIMs and approve, reject or delete them
- Dashboard showing the logged-in user and role

**Security improvements** (details and code in [SECURITY.md](SECURITY.md))

- Passwords hashed with scrypt and a password strength rule
- Input validation on all forms
- Protection against SQL injection (parameterised queries)
- Protection against XSS (output escaping)
- Role-based access control and a SIM ownership check (no IDOR)
- Secure session cookies with a 30-minute expiry
- Secret key kept in a private `.env` file
- Custom error pages, debug mode off, errors logged to a file
- HTTPS (self-signed certificate)

## Project structure

```
vaishnavi-RiyaSim/
├── middleware/        # security helpers
│   ├── auth.py        # login_required and admin_required checks
│   ├── errors.py      # custom error pages and error logging
│   └── validators.py  # password and input validation
├── models/            # database tables (User, Plan, Sim)
├── routes/            # pages grouped by feature
│   ├── auth.py        # register, login, logout
│   ├── plans.py       # plans CRUD
│   └── sims.py        # SIM requests and approval
├── static/            # CSS
├── templates/         # HTML pages
├── tests/             # pytest tests
├── docs/screenshots/  # evidence screenshots
├── .env.example       # example settings (no real secrets)
├── .gitignore
├── app.py             # starts the application
├── requirements.txt   # Python packages
├── seed.py            # fills the database with demo data
├── README.md
└── SECURITY.md        # before and after for each fix
```

## Setup and installation

These steps are for Windows with PowerShell. You need Python 3.13 and Git.

1. **Clone the repository**

   ```
   git clone https://github.com/VaishnaviP16-code/vaishnavi-RiyaSim.git
   cd vaishnavi-RiyaSim
   ```

2. **Create and activate a virtual environment**

   ```
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```

3. **Install the packages**

   ```
   python -m pip install -r requirements.txt
   ```

4. **Create your settings file.** Copy `.env.example` to a new file called `.env` and fill in the values:

   ```
   SECRET_KEY=<a long random value>
   ADMIN_PASSWORD=<a strong password for the admin account>
   CUSTOMER_PASSWORD=<a strong password for the demo customer>
   ```

   To make a secret key:

   ```
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

   The passwords need at least 12 characters with upper and lower case letters, a number and a symbol.

5. **Create the HTTPS certificate** (self-signed). Git for Windows includes OpenSSL:

   ```
   New-Item -ItemType Directory -Force certificates
   $gitroot = Split-Path (Split-Path (Get-Command git).Source)
   $ssl = (Get-ChildItem $gitroot -Recurse -Filter openssl.exe | Select-Object -First 1).FullName
   $env:OPENSSL_CONF = (Get-ChildItem $gitroot -Recurse -Filter openssl.cnf | Select-Object -First 1).FullName
   & $ssl req -x509 -newkey rsa:2048 -nodes -keyout certificates\key.pem -out certificates\cert.pem -days 365 -subj "/CN=localhost"
   ```

   On other systems, the same thing is: `openssl req -x509 -newkey rsa:2048 -nodes -keyout certificates/key.pem -out certificates/cert.pem -days 365 -subj "/CN=localhost"`

6. **Create the database with demo data**

   ```
   python seed.py
   ```

   This creates an `admin` account and a `customer1` account (with the passwords from `.env`) and three sample plans.

7. **Run the app**

   ```
   python app.py
   ```

   Open **https://127.0.0.1:5443**. The browser warns about the certificate because it is self-signed. Choose **Advanced**, then **Proceed**.

**Troubleshooting:** On some Windows laptops, Smart App Control blocks small compiled files inside SQLAlchemy, and Python stops with "DLL load failed". Deleting those files makes SQLAlchemy use its plain-Python code instead:

```
Get-ChildItem venv\Lib\site-packages\sqlalchemy -Recurse -Filter *.pyd | Remove-Item
```

## Usage guidelines

- **Register** a new customer from the Register link. The password must meet the rules above.
- **Log in** as a customer to see **Plans**, request a SIM on the **SIMs** page, view your SIMs and cancel one.
- **Log in as `admin`** to add, edit or delete plans, and to approve, reject or delete any SIM request.
- Customers cannot open admin pages or other customers' SIMs; the app shows a "403 permission" page.
- Your session ends automatically after 30 minutes.

## Security improvements

A short list is below; every fix has its before and after code in **[SECURITY.md](SECURITY.md)**.

| Area | Improvement |
|---|---|
| Authentication | scrypt password hashing, password strength rule, same message for wrong user or password |
| Authorization | Admin-only routes, SIM ownership check |
| Session management | HttpOnly, SameSite=Strict, Secure, 30-minute lifetime, secret key from `.env` |
| Data validation | Allow-list checks on usernames and plan fields, plan existence check |
| Injection and XSS | Parameterised ORM queries, template escaping |
| Error handling | Debug off, custom error pages, errors in `app.log` |
| Transport | HTTPS with a self-signed certificate |

**Not implemented:** CSRF tokens, rate limiting, security headers and audit logging. These are listed as known limitations in SECURITY.md.

## Testing process

Install the testing tools, then run them:

```
python -m pip install pytest bandit
python -m pytest -v
python -m bandit -r app.py seed.py middleware models routes
```

- **Functional tests (pytest):** login, adding a plan as admin, and requesting a SIM as a customer.
- **Security tests (pytest), three features:**
  1. Password security: weak passwords are rejected and stored passwords are hashed.
  2. Access control: a customer cannot open an admin page or another customer's SIM.
  3. SQL injection: an injection attempt in the login form does not log anyone in.
- **Result:** all 8 tests pass.
- **Static analysis (Bandit):** [write your result here, for example: one low-severity finding (B311, `random` used for phone numbers in `routes/sims.py`), noted as an area for improvement].

Screenshots of the tests and the before/after checks are in `docs/screenshots` and are shown in SECURITY.md.

## Contributions and references

**My contributions:** I designed and built the application, wrote the weak baseline version, applied and documented each security fix, wrote the tests, and made the commits. I used an AI assistant (Claude) for guidance on Flask, Git and secure coding practices, and I have declared this in my report.

**Frameworks and libraries:** Flask, Flask-SQLAlchemy and SQLAlchemy, Werkzeug, python-dotenv, Bootstrap 5.3.3, pytest, Bandit.

**References**

[1] OWASP Foundation, "OWASP Top 10:2021," 2021. [Online]. Available: https://owasp.org/Top10/. Accessed: Dec. 2026.

[2] Pallets, "Flask Documentation." [Online]. Available: https://flask.palletsprojects.com/. Accessed: Dec. 2026.

[3] OWASP Foundation, "Password Storage Cheat Sheet." [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html. Accessed: Dec. 2026.

[4] OWASP Foundation, "SQL Injection Prevention Cheat Sheet." [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html. Accessed: Dec. 2026.

[5] PyCQA, "Bandit documentation." [Online]. Available: https://bandit.readthedocs.io/. Accessed: Dec. 2026.

[6] pytest-dev, "pytest documentation." [Online]. Available: https://docs.pytest.org/. Accessed: Dec. 2026.

