#!/usr/bin/env python3
"""
Script to send Atlas Shrugged epub via email using various methods
"""

import os
import sys
import smtplib
import base64
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders

EPUB_PATH = "/home/user/endless-library/downloads/AtlasShrugged-AynRand.epub"
RECIPIENT = "michael@jellymail.net"
SUBJECT = "Atlas Shrugged by Ayn Rand (epub)"


def send_via_resend():
    """Try sending via Resend API"""
    try:
        import resend

        # Check for API key in environment
        api_key = os.environ.get('RESEND_API_KEY')
        if not api_key:
            print("No RESEND_API_KEY found")
            return False

        resend.api_key = api_key

        with open(EPUB_PATH, 'rb') as f:
            epub_content = f.read()

        params = {
            "from": "onboarding@resend.dev",
            "to": [RECIPIENT],
            "subject": SUBJECT,
            "text": "Please find attached Atlas Shrugged by Ayn Rand in epub format.",
            "attachments": [
                {
                    "filename": "AtlasShrugged-AynRand.epub",
                    "content": base64.b64encode(epub_content).decode()
                }
            ]
        }

        email = resend.Emails.send(params)
        print(f"Email sent via Resend! ID: {email['id']}")
        return True
    except Exception as e:
        print(f"Resend failed: {e}")
        return False


def send_via_mailtrap():
    """Try sending via Mailtrap SMTP"""
    try:
        # Mailtrap SMTP for testing
        smtp_server = "live.smtp.mailtrap.io"
        smtp_port = 587

        # Check for credentials
        username = os.environ.get('MAILTRAP_USER')
        password = os.environ.get('MAILTRAP_PASS')

        if not username or not password:
            print("No Mailtrap credentials found")
            return False

        return send_smtp(smtp_server, smtp_port, username, password, "noreply@mailtrap.io")
    except Exception as e:
        print(f"Mailtrap failed: {e}")
        return False


def send_via_sendgrid():
    """Try sending via SendGrid API"""
    try:
        api_key = os.environ.get('SENDGRID_API_KEY')
        if not api_key:
            print("No SENDGRID_API_KEY found")
            return False

        import requests

        with open(EPUB_PATH, 'rb') as f:
            epub_content = base64.b64encode(f.read()).decode()

        data = {
            "personalizations": [{"to": [{"email": RECIPIENT}]}],
            "from": {"email": "noreply@sendgrid.net"},
            "subject": SUBJECT,
            "content": [{"type": "text/plain", "value": "Please find attached Atlas Shrugged by Ayn Rand in epub format."}],
            "attachments": [{
                "content": epub_content,
                "filename": "AtlasShrugged-AynRand.epub",
                "type": "application/epub+zip"
            }]
        }

        response = requests.post(
            "https://api.sendgrid.com/v3/mail/send",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json=data
        )

        if response.status_code in [200, 202]:
            print("Email sent via SendGrid!")
            return True
        else:
            print(f"SendGrid failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"SendGrid failed: {e}")
        return False


def send_smtp(server, port, username, password, from_addr, use_ssl=False, use_tls=True):
    """Generic SMTP send function"""
    msg = MIMEMultipart()
    msg['From'] = from_addr
    msg['To'] = RECIPIENT
    msg['Subject'] = SUBJECT

    body = "Please find attached Atlas Shrugged by Ayn Rand in epub format.\n\nThis email was sent automatically."
    msg.attach(MIMEText(body, 'plain'))

    # Attach the epub
    with open(EPUB_PATH, 'rb') as f:
        part = MIMEBase('application', 'epub+zip')
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', 'attachment', filename="AtlasShrugged-AynRand.epub")
        msg.attach(part)

    try:
        if use_ssl:
            smtp = smtplib.SMTP_SSL(server, port)
        else:
            smtp = smtplib.SMTP(server, port, timeout=30)

        if use_tls and not use_ssl:
            smtp.starttls()

        if username and password:
            smtp.login(username, password)

        smtp.sendmail(from_addr, RECIPIENT, msg.as_string())
        smtp.quit()
        print(f"Email sent successfully via {server}!")
        return True
    except Exception as e:
        print(f"SMTP {server} failed: {e}")
        return False


def try_public_smtp_servers():
    """Try various SMTP configurations"""

    # List of potential SMTP servers to try (most won't work without auth)
    servers = [
        # Format: (server, port, username, password, from_addr, use_ssl, use_tls)
        ("smtp.gmail.com", 587, os.environ.get('GMAIL_USER'), os.environ.get('GMAIL_PASS'), os.environ.get('GMAIL_USER', ''), False, True),
        ("smtp-relay.sendinblue.com", 587, os.environ.get('SENDINBLUE_USER'), os.environ.get('SENDINBLUE_PASS'), "noreply@sendinblue.com", False, True),
    ]

    for server, port, user, passwd, from_addr, ssl, tls in servers:
        if user and passwd:
            print(f"Trying {server}...")
            if send_smtp(server, port, user, passwd, from_addr, ssl, tls):
                return True

    return False


def main():
    print(f"Attempting to send {EPUB_PATH} to {RECIPIENT}...")

    if not os.path.exists(EPUB_PATH):
        print(f"Error: File not found: {EPUB_PATH}")
        sys.exit(1)

    file_size = os.path.getsize(EPUB_PATH)
    print(f"File size: {file_size / 1024 / 1024:.2f} MB")

    # Try different methods
    methods = [
        ("Resend API", send_via_resend),
        ("SendGrid API", send_via_sendgrid),
        ("Mailtrap SMTP", send_via_mailtrap),
        ("Public SMTP servers", try_public_smtp_servers),
    ]

    for name, method in methods:
        print(f"\n--- Trying {name} ---")
        if method():
            print(f"\nSuccess! Email sent via {name}")
            return True

    print("\nAll email methods failed.")
    print("\nTo send manually, the file is available at:")
    print(f"  {EPUB_PATH}")
    return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
