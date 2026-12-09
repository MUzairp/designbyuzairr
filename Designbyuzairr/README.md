# Designbyuzairr

A minimal, responsive custom-font portfolio and order-request website built with Flask.

## Included
- One-page portfolio and font showcase
- Custom font project request form ($25–$600)
- Optional reference attachments
- Unique order reference and confirmation page
- Admin login and order dashboard
- Order status updates and private attachment downloads
- Optional SMTP email notification

## Add your logo
Place your `logo.png` file inside `static/`. The same image is used as the header logo and favicon.

## Run locally (Mac)
```bash
cd Designbyuzairr
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Configure admin login
Generate a password hash:
```bash
python make_password.py
```
Copy the printed hash. Before starting the app, set:
```bash
export SECRET_KEY='replace-with-a-long-random-secret'
export ADMIN_USERNAME='your-admin-username'
export ADMIN_PASSWORD_HASH='paste-the-generated-hash'
```
The default admin password hash is intentionally blank, so admin login is disabled until configured.

## Optional email notifications
Set these environment variables in your local shell:
```bash
export ADMIN_EMAIL='your-email@example.com'
export SMTP_HOST='smtp.gmail.com'
export SMTP_PORT='587'
export SMTP_USER='your-email@example.com'
export SMTP_PASSWORD='your-Google-App-Password'
```
Never put real passwords or app passwords in source files or GitHub.

## Important hosting note
This starter uses local SQLite (`orders.db`) and local file storage (`private_uploads/`). They are suitable for local development and a single persistent server, but **not reliable on Vercel's ephemeral serverless filesystem**. Before accepting real customer orders on Vercel, the app must be connected to a persistent hosted database and file-storage service. Vercel Hobby is also restricted to personal, non-commercial use; check the current plan terms before deploying a commercial business site.
