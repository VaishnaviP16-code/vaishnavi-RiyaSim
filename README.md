## Project Overview

RIYA SIM is a small web application where customers can browse recharge plans and request SIM cards, and an administrator can manage plans and approve or reject SIM requests.

I built it as an individual project to show how a web application can be designed and developed with security in mind. The first version was deliberately weak. I then fixed each weakness one by one and documented every fix. Its main security focus is password handling, access control and protection against injection attacks.

- **Secure version:** branch [main](https://github.com/VaishnaviP16-code/vaishnavi-RiyaSim/tree/main)
- **Weak version (before):** branch [vulnerable-baseline](https://github.com/VaishnaviP16-code/vaishnavi-RiyaSim/tree/vulnerable-baseline)

## Features 
**Customer Features**

- registration, login and logout
- Plans: customer can view
- SIM cards: customers request a SIM, view their own SIMs and cancel them
- Dashboard showing the logged-in user and role

**Admin Features**
- registration, login and logout
- Plans: admins can add, edit and delete (CURD)
- SIM cards: admins can view all SIMs and approve, reject or delete them
- Dashboard showing the logged-in user and role

## Security improvements

| # | Security Feature | Implementation |
|---|------------------|----------------|
| 1 | Password Hashing | Passwords hashed using scrypt with a password strength rule. |
| 2 | Input Validation | Input validation implemented on all forms. |
| 3 | SQL Injection | Parameterised queries used to prevent SQL injection attacks. |
| 4 | XSS Prevention | Output escaping implemented to prevent Cross-Site Scripting.|
| 5 | Access Control | Role-based access control and SIM ownership checks implemented to prevent IDOR. |
| 6 | Session Management | Secure session cookies with a 30-minute expiry. |
| 7 | Secret Management | Secret key stored securely in a private .env file. |
| 8 | Error Handling & Logging | Custom error pages, debug mode disabled, and errors logged to a file. |
| 9 | HTTPS | Self-signed ssl, Http redirects to Https. |

For detailed before/after comparisons see [SECURITY.md](https://github.com/VaishnaviP16-code/vaishnavi-RiyaSim/blob/main/SECURITY.md)

## Project structure

vaishnavi-RiyaSim/
├── middleware/        # security helpers
│   ├── auth.py        # login required and admin required checks
│   ├── errors.py      # custom error pages and error logging
│   └── validators.py  # password and input validation
├── models/            # database tables (User, Plan, Sim)
├── routes/            # pages consisting feature
│   ├── auth.py        # register, login, logout
│   ├── plans.py       # CRUD
│   └── sims.py        # SIM requests and approval
├── static/            # CSS
├── templates/         # HTML pages
├── tests/             # pytest tests
├── docs/screenshots/  # evidence screenshots
├── .env.example       # example settings (no real secrets)
├── .gitignore         # ignored files
├── app.py             # starts the application
├── requirements.txt   # Python packages needed
├── seed.py            # fills the database with demo data
├── README.md          # reading data
└── SECURITY.md        # before and after for each fix

## Setup and installation

**Prerequisites**
- Python 3.13
- SQLAlchemy
- Git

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

   The passwords needs 12 characters with upper and lower case letters, a number and a symbol.

5. **Create the HTTPS certificate** (self-signed). Git for Windows includes OpenSSL:

   `openssl req -x509 -newkey rsa:2048 -nodes -keyout certificates/key.pem -out certificates/cert.pem -days 365 -subj "/CN=localhost"`

6. **Create the database with demo data**

   ```
   python seed.py
   ```

7. **Run the app**

   ```
   python app.py
   ```
8. **Access the application**

- HTTPS: https://127.0.0.1:5443
- HTTP: http://127.0.0.1:5000 (redirects to HTTPS)

## Usage 

**Regular User**

1. Go to [https://127.0.0.1:5443](https://127.0.0.1:5443).
2. Click Register to create a new customer account.
3. Log in using your customer credentials.
4. Navigate to the Plans page to view available SIM plans.
5. Go to the SIMs page and request a new SIM.
6. View your requested and approved SIMs.
7. Cancel a SIM if required.
8. Your session automatically expires after 30 minutes.

**Admin User**

1. Log in using the admin account.
2. Navigate to the Plans page to add, edit or delete SIM plans.
3. Manage SIM requests by approving or rejecting them.
4. View and delete any SIM request.
5. Access admin pages for user and SIM management.

**Access Control**

1. Customers cannot access admin pages.
2. Customers cannot view or manage other customers' SIMs.
3. Unauthorized access displays a 403 error page.

## Testing

Pytest and Bandit were used for testing.

| **Tool** | **Type** | **Result** |
| -------- | -------- | ---------- |
| Pytest | Functional and security testing | All 8 tests passed |
| Bandit | Static Application Security Testing (SAST) | Issue: [B311:blacklist] Standard pseudo-random generators are not suitable for security/cryptographic purposes.|

   Bandit - Severity: Low, Confidence: High
   [CWE: CWE-330](https://cwe.mitre.org/data/definitions/330.html)
   [More Info:](https://bandit.readthedocs.io/en/1.9.4/blacklists/blacklist_calls.html#b311-random)
  Location: routes\sims.py:28:28

### Security Features Tested

| **Feature** | **Test** | **Result** |
| ----------- | -------- | ---------- |
| Password Security | Weak password submission and stored password verification | Weak passwords rejected and passwords stored as hashes |
| Access Control | Customer accessing an admin page | Access denied |
| Access Control | Customer accessing another customer's SIM | Access denied |
| SQL Injection | SQL injection attempt in login form | Injection attempt unsuccessful |
| Functional Testing | Admin adding a new plan | Test passed |
| Functional Testing | Customer requesting a SIM | Test passed |
| Functional Testing | Customer login | Test passed |

### Known Limitations

| **Issue** | **Reason** |
| --------- | ---------- |
| CSRF Protection | No CSRF tokens are implemented. SameSite=Strict cookies provide partial protection. |
| Self-Signed Certificate | Browsers display security warnings because the HTTPS certificate is self-signed. |
| Static Analysis Finding | Bandit reports one low-severity B311 finding because random is used to generate phone numbers in routes/sims.py. |

### Security improvements

| Area | Improvement |
|---|---|
| Authentication | scrypt password hashing, password strength rule, same message for wrong user or password |
| Authorization | Admin only routes, SIM ownership check |
| Session management | HttpOnly, SameSite(Strict), Secure, 30-minute lifetime, secret key from .env |
| Data validation | Allow-list checks on usernames, plan existence check |
| Injection and XSS | Parameterised ORM queries, template escaping |
| Error handling | Debug off, custom error pages, errors in app.log |
| HTTPS | HTTPS with a self-signed certificate |

### My Contributions

 I designed and developed the application myself. I first created a baseline version with security weaknesses, then identified and fixed those issues one by one. I also documented the security improvements(Authentication, Authorization, Secure Session Management, Input Validation, Protection against Injection Attacks, HTTPS), wrote test cases to check the application, and managed the project commits.
For learning and guidance on Python, Flask and Git, I referred to MySirG and Apna College YouTube channels.

Frameworks and Libraries Used: Flask, SQLAlchemy, Werkzeug, python-dotenv, Bootstrap 5.3.3, pytest and Bandit.

### References

- Emmet, Emmet Cheat Sheet. Emmet Documentation. https://docs.emmet.io/cheat-sheet/.
- W3Schools, W3Schools Online Web Tutorials. https://www.w3schools.com/.
- OWASP Foundation, OWASP Top 10: https://owasp.org/Top10/.
- Pallets, Flask Documentation. https://flask.palletsprojects.com/.
- OWASP Foundation, Password Storage Cheat Sheet. https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html.
- OWASP Foundation, SQL Injection Prevention Cheat Sheet. https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html.
- PyCQA, Bandit documentation. https://bandit.readthedocs.io/.