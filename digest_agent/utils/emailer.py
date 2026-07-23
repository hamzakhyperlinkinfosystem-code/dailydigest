from __future__ import annotations
import os
import ssl
import smtplib
from email.message import EmailMessage

def send_email(subject: str, body: str, to_email: str | None = None):
    user = os.environ["GMAIL_USER"]
    app_password = os.environ["GMAIL_APP_PASSWORD"]
    to_email = to_email or os.getenv("EMAIL_TO", user)

    msg = EmailMessage()
    msg["From"] = user
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    context = ssl.create_default_context()
    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(user, app_password)
        server.send_message(msg)