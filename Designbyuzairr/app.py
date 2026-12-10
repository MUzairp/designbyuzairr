
import os
import re
import secrets
import smtplib

from datetime import datetime, timezone
from email.message import EmailMessage
from functools import wraps

import psycopg
from psycopg.rows import dict_row

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, abort, send_from_directory
)

from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename

from config import Config


app = Flask(__name__)
app.config.from_object(Config)

# Temporary upload directory
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


FONT_TYPES = [
    "Sans-Serif",
    "Color Font",
    "Handwriting",
    "Monospace (fixed-width)"
]

STATUSES = [
    "New",
    "Reviewed",
    "Awaiting payment",
    "In progress",
    "Preview sent",
    "Completed",
    "Cancelled"
]

ALLOWED_EXTENSIONS = {
    "jpg", "jpeg", "png", "pdf", "txt",
    "mp4", "doc", "docx", "zip"
}


# ---------------- DATABASE ----------------

def db():
    database_url = app.config["DATABASE_URL"]

    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is missing. Configure your PostgreSQL connection."
        )

    return psycopg.connect(
        database_url,
        row_factory=dict_row,
        connect_timeout=10
    )


def init_db():
    with db() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id BIGSERIAL PRIMARY KEY,
                order_code TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL,
                font_type TEXT NOT NULL,
                description TEXT NOT NULL,
                budget INTEGER NOT NULL,
                files TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'New',
                created_at TEXT NOT NULL
            )
        """)


# ---------------- FILE VALIDATION ----------------

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# ---------------- ADMIN AUTHENTICATION ----------------

def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(
                url_for("admin_login", next=request.path)
            )

        return view(*args, **kwargs)

    return wrapped


# ---------------- EMAIL NOTIFICATION ----------------

def send_order_email(order):
    if not all([
        app.config["SMTP_HOST"],
        app.config["SMTP_USER"],
        app.config["SMTP_PASSWORD"],
        app.config["ADMIN_EMAIL"]
    ]):
        return

    try:
        message = EmailMessage()

        message["Subject"] = (
            f'New font order: {order["order_code"]}'
        )

        message["From"] = app.config["SMTP_USER"]
        message["To"] = app.config["ADMIN_EMAIL"]

        message.set_content(
            f'New font order received\n\n'
            f'Order: {order["order_code"]}\n'
            f'Name: {order["full_name"]}\n'
            f'Email: {order["email"]}\n'
            f'Font type: {order["font_type"]}\n'
            f'Budget: ${order["budget"]}\n\n'
            f'Description:\n{order["description"]}'
        )

        with smtplib.SMTP(
            app.config["SMTP_HOST"],
            app.config["SMTP_PORT"],
            timeout=15
        ) as server:

            server.starttls()

            server.login(
                app.config["SMTP_USER"],
                app.config["SMTP_PASSWORD"]
            )

            server.send_message(message)

    except Exception:
        app.logger.exception(
            "Order notification email failed"
        )


# ---------------- HOME PAGE ----------------

@app.get("/")
def home():
    return render_template(
        "index.html",
        font_types=FONT_TYPES
    )


# ---------------- PLACE ORDER ----------------

@app.post("/place-order")
def place_order():

    name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip()
    font_type = request.form.get("font_type", "").strip()
    description = request.form.get("description", "").strip()
    budget_raw = request.form.get("budget", "").strip()

    if not name or len(name) > 100:
        flash("Please enter your full name.", "error")
        return redirect(url_for("home") + "#order")

    if (
        not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)
        or len(email) > 254
    ):
        flash("Please enter a valid email address.", "error")
        return redirect(url_for("home") + "#order")

    if font_type not in FONT_TYPES:
        flash("Please select a font type.", "error")
        return redirect(url_for("home") + "#order")

    if not description or len(description) > 5000:
        flash(
            "Please describe the font you need (maximum 5,000 characters).",
            "error"
        )
        return redirect(url_for("home") + "#order")

    try:
        budget = int(budget_raw)
    except ValueError:
        budget = 0

    if not 25 <= budget <= 600:
        flash(
            "Your budget must be between $25 and $600.",
            "error"
        )
        return redirect(url_for("home") + "#order")

    saved_files = []
    uploads = request.files.getlist("attachments")

    for uploaded in uploads:

        if not uploaded or not uploaded.filename:
            continue

        if not allowed_file(uploaded.filename):
            flash(
                "Unsupported file type. Please check the accepted formats.",
                "error"
            )
            return redirect(url_for("home") + "#order")

        safe_name = secure_filename(uploaded.filename)

        stored_name = (
            f"{secrets.token_hex(8)}_{safe_name}"
        )

        uploaded.save(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                stored_name
            )
        )

        saved_files.append(stored_name)

    order_code = "UZ-" + secrets.token_hex(4).upper()

    created_at = datetime.now(
        timezone.utc
    ).strftime("%Y-%m-%d %H:%M UTC")

    with db() as connection:

        connection.execute("""
            INSERT INTO orders
            (
                order_code,
                full_name,
                email,
                font_type,
                description,
                budget,
                files,
                created_at
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            order_code,
            name,
            email,
            font_type,
            description,
            budget,
            "|".join(saved_files),
            created_at
        ))

        order = connection.execute(
            """
            SELECT * FROM orders
            WHERE order_code = %s
            """,
            (order_code,)
        ).fetchone()

    send_order_email(order)

    return render_template(
        "confirmation.html",
        order=order
    )


# ---------------- ADMIN LOGIN ----------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username", "")
        password = request.form.get("password", "")

        password_hash = app.config["ADMIN_PASSWORD_HASH"]

        if (
            app.config["ADMIN_USERNAME"]
            and password_hash
            and username == app.config["ADMIN_USERNAME"]
            and check_password_hash(password_hash, password)
        ):
            session["admin_logged_in"] = True

            return redirect(
                request.args.get("next")
                or url_for("admin_orders")
            )

        flash("Incorrect username or password.", "error")

    return render_template("admin_login.html")


# ---------------- ADMIN LOGOUT ----------------

@app.post("/admin/logout")
@admin_required
def admin_logout():

    session.clear()

    return redirect(url_for("home"))


# ---------------- ADMIN ORDERS ----------------

@app.get("/admin")
@admin_required
def admin_orders():

    with db() as connection:

        orders = connection.execute(
            """
            SELECT * FROM orders
            ORDER BY id DESC
            """
        ).fetchall()

    return render_template(
        "admin.html",
        orders=orders,
        statuses=STATUSES
    )


# ---------------- UPDATE ORDER STATUS ----------------

@app.post("/admin/order/<int:order_id>/status")
@admin_required
def update_status(order_id):

    status = request.form.get("status", "")

    if status not in STATUSES:
        abort(400)

    with db() as connection:

        connection.execute(
            """
            UPDATE orders
            SET status = %s
            WHERE id = %s
            """,
            (status, order_id)
        )

    flash("Order status updated.", "success")

    return redirect(url_for("admin_orders"))


# ---------------- ADMIN FILE DOWNLOAD ----------------

@app.get("/admin/files/<path:filename>")
@admin_required
def admin_file(filename):

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename,
        as_attachment=True
    )


# ---------------- UPLOAD ERROR ----------------

@app.errorhandler(413)
def too_large(_error):

    flash(
        "The total upload size is too large. Please reduce your attachments.",
        "error"
    )

    return redirect(url_for("home") + "#order")


# ---------------- INITIALIZE DATABASE ----------------

init_db()


if __name__ == "__main__":
    app.run(debug=True)
