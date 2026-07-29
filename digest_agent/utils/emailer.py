from __future__ import annotations
import os
import ssl
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()
def send_email(subject: str, body: str, to_email: str | None = None):
    user = os.environ["GMAIL_USER"]
    app_password = os.environ["GMAIL_APP_PASSWORD"]
    
    receivers_file = os.path.join(os.path.dirname(__file__), "receivers.txt") #create your own receivers.txt in utils folder only for the recipients
    with open(receivers_file, "r") as f:
        recipients = [line.strip() for line in f if line.strip()]

    context = ssl.create_default_context()
    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(user, app_password)
        
        for recipient in recipients:
            msg = EmailMessage()
            msg["From"] = user
            msg["To"] = recipient
            msg["Subject"] = subject
            msg.set_content(body, subtype='html')
            
            server.send_message(msg)