from flask import Flask, render_template, request, redirect, url_for, flash, Response
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "medical-camp-secret-key"
DB_NAME = "medical_camp.db"

CAMPS = [
    {"name":"General Health Checkup Camp","date":"15 July 2026","location":"Community Hall, Puducherry","service":"BP, sugar, BMI, general consultation"},
    {"name":"Eye Care & Vision Screening Camp","date":"20 July 2026","location":"PTU Campus, Puducherry","service":"Eye test, vision screening, eye-care awareness"},
    {"name":"Dental Care Awareness Camp","date":"25 July 2026","location":"City Health Centre, Puducherry","service":"Dental checkup, oral hygiene guidance"},
    {"name":"Blood Donation Awareness Camp","date":"30 July 2026","location":"Government Hospital, Puducherry","service":"Blood donation awareness and health screening"},
]

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            camp TEXT NOT NULL,
            registered_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def home():
    return render_template("index.html", camps=CAMPS)

@app.route("/camps")
def camps():
    return render_template("camps.html", camps=CAMPS)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        age = request.form.get("age", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        camp = request.form.get("camp", "").strip()

        if not name or not age or not phone or not camp:
            flash("Please fill all required fields.", "error")
            return redirect(url_for("register"))

        if not age.isdigit() or int(age) < 1 or int(age) > 120:
            flash("Please enter a valid age.", "error")
            return redirect(url_for("register"))

        if not phone.isdigit() or len(phone) != 10:
            flash("Please enter a valid 10-digit mobile number.", "error")
            return redirect(url_for("register"))

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO registrations (name, age, phone, email, camp, registered_at) VALUES (?, ?, ?, ?, ?, ?)",
            (name, int(age), phone, email, camp, datetime.now().strftime("%d-%m-%Y %I:%M %p"))
        )
        conn.commit()
        conn.close()

        flash("Registration successful! Your medical camp seat has been confirmed.", "success")
        return redirect(url_for("register"))

    return render_template("register.html", camps=CAMPS)

@app.route("/admin")
def admin():
    search = request.args.get("search", "").strip()
    conn = get_db_connection()

    if search:
        participants = conn.execute("""
            SELECT * FROM registrations
            WHERE name LIKE ? OR phone LIKE ? OR camp LIKE ?
            ORDER BY id DESC
        """, (f"%{search}%", f"%{search}%", f"%{search}%")).fetchall()
    else:
        participants = conn.execute("SELECT * FROM registrations ORDER BY id DESC").fetchall()

    total = conn.execute("SELECT COUNT(*) AS count FROM registrations").fetchone()["count"]
    conn.close()

    return render_template("admin.html", participants=participants, total=total, search=search)

@app.route("/download")
def download():
    conn = get_db_connection()
    participants = conn.execute("SELECT * FROM registrations ORDER BY id DESC").fetchall()
    conn.close()

    csv_data = "ID,Name,Age,Phone,Email,Camp,Registered At\n"
    for p in participants:
        csv_data += f'{p["id"]},{p["name"]},{p["age"]},{p["phone"]},{p["email"]},{p["camp"]},{p["registered_at"]}\n'

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=medical_camp_registrations.csv"}
    )

@app.route("/contact")
def contact():
    return render_template("contact.html")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)