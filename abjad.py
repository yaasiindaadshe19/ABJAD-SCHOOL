from flask import (
    Flask, render_template_string, request,
    redirect, session, flash
)
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
import os

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-development-only-key"
)

DB = "school.db"


# DATABASE
def database():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with database() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)


# DESIGN: NAVY BLUE, BLUE AND WHITE
STYLE = """
•⁠  ⁠{
    box-sizing: border-box;
}

body {
    margin: 0;
    background: #FFFFFF;
    font-family: Arial, sans-serif;
    color: #142B5E;
}

.page {
    width: 90%;
    max-width: 660px;
    min-height: 100vh;
    margin: auto;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 40px 0;
}

h1 {
    color: #142B5E;
    font-size: 55px;
    margin-bottom: 45px;
    font-weight: bold;
}

label {
    display: block;
    font-size: 20px;
    margin-bottom: 10px;
}

input {
    width: 100%;
    height: 65px;
    border: 2px solid #DCE4F0;
    border-radius: 17px;
    padding: 15px;
    font-size: 18px;
    margin-bottom: 28px;
}

input:focus {
    outline: 2px solid #2563EB;
}

button {
    width: 100%;
    height: 70px;
    background: #142B5E;
    color: white;
    border: none;
    border-radius: 17px;
    font-size: 22px;
    cursor: pointer;
}

button:hover {
    background: #2563EB;
}

a {
    color: #2563EB;
    font-size: 19px;
    margin-top: 30px;
    display: inline-block;
}

.message {
    background: #EEF4FF;
    color: #142B5E;
    padding: 14px;
    border-radius: 10px;
    margin-bottom: 20px;
}

.dashboard {
    text-align: center;
}

@media(max-width: 480px) {
    h1 {
        font-size: 42px;
    }
}
"""


# PAGE TEMPLATE
def page(content):
    rendered_content = render_template_string(content)

    return render_template_string("""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport"
              content="width=device-width, initial-scale=1.0">
        <title>ABJAD SCHOOL</title>
        <style>{{ style }}</style>
    </head>
    <body>
        {{ content|safe }}
    </body>
    </html>
    """, style=STYLE, content=rendered_content)


# HOME
@app.route("/")
def home():
    if "user" in session:
        return redirect("/dashboard")

    return redirect("/login")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        with database() as db:
            user = db.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()

        if user and check_password_hash(
            user["password"], password
        ):
            session["user"] = email
            return redirect("/dashboard")

        flash("Email ama Password waa khalad!")

    return page("""
    <main class="page">

        <h1>ABJAD SCHOOL</h1>

        {% for msg in get_flashed_messages() %}
            <div class="message">{{ msg }}</div>
        {% endfor %}

        <form method="POST">

            <label>Email</label>
            <input type="email"
                   name="email"
                   required>

            <label>Password</label>
            <input type="password"
                   name="password"
                   required>

            <button type="submit">
                Log in
            </button>

        </form>

        <a href="/signup">
            Create new account
        </a>

    </main>
    """)


# CREATE ACCOUNT
@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        if not email:
            flash("Email geli!")

        elif password != confirm:
            flash("Labada Password isku mid ma aha!")

        elif len(password) < 8 or password.isdigit():
            flash("Password-ku waa inuu ugu yaraan 8 xaraf noqdaa!")

        else:
            try:
                with database() as db:
                    db.execute(
                        """
                        INSERT INTO users (email, password)
                        VALUES (?, ?)
                        """,
                        (
                            email,
                            generate_password_hash(password)
                        )
                    )

                session["user"] = email
                return redirect("/dashboard")

            except sqlite3.IntegrityError:
                flash("Email-kan horay ayaa loo isticmaalay!")

    return page("""
    <main class="page">

        <h1>Create account</h1>

        {% for msg in get_flashed_messages() %}
            <div class="message">{{ msg }}</div>
        {% endfor %}

        <form method="POST">

            <label>Email:</label>
            <input type="email"
                   name="email"
                   required>

            <label>Password:</label>
            <input type="password"
                   name="password"
                   minlength="8"
                   required>

            <label>Password confirmation:</label>
            <input type="password"
                   name="confirm"
                   required>

            <button type="submit">
                Sign up
            </button>

        </form>

        <a href="/login">
            I already have an account
        </a>

    </main>
    """)


# DASHBOARD
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    return page("""
    <main class="page dashboard">

        <h1>ABJAD SCHOOL</h1>

        <h2>Welcome to your School!</h2>

        <p>
            You are successfully logged in.
        </p>

        <p>
            Account: {{ session['user'] }}
        </p>

        <a href="/logout">
            Log out
        </a>

    </main>
    """)


# LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


# START WEBSITE

# START WEBSITE

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)