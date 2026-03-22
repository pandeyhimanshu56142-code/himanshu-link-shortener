from flask import Flask, render_template, request, redirect, session
import sqlite3
import string
import random

app = Flask(__name__)
app.secret_key = "secret123"

def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS links(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        original TEXT,
        short TEXT,
        clicks INTEGER DEFAULT 0
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

def generate_short():
    return ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(6))

@app.route("/", methods=["GET", "POST"])
def index():
    short_link = None

    if request.method == "POST":
        original = request.form["link"]
        short = generate_short()

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO links(original, short) VALUES (?,?)", (original, short))
        conn.commit()
        conn.close()

        short_link = request.host_url + short

    return render_template("index.html", short_link=short_link)

@app.route("/<short>")
def redirect_link(short):
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT original, clicks FROM links WHERE short=?", (short,))
    data = cur.fetchone()

    if data:
        original, clicks = data
        cur.execute("UPDATE links SET clicks=? WHERE short=?", (clicks+1, short))
        conn.commit()
        conn.close()
        return redirect(original)

    return "Link not found"

@app.route("/admin")
def admin():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM links")
    data = cur.fetchall()

    conn.close()
    return render_template("admin.html", data=data)

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (user,pwd))
        data = cur.fetchone()
        conn.close()

        if data:
            session["user"] = user
            return redirect("/admin")
        else:
            return "Login Failed"

    return render_template("login.html")

if __name__ == "__main__":
    app.run(debug=True)
