#!/usr/bin/env python3
"""
Attempt to send email directly to recipient's mail server
"""

import socket
import smtplib
import dns.resolver
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders
import os

EPUB_PATH = "/home/user/endless-library/downloads/AtlasShrugged-AynRand.epub"
RECIPIENT = "michael@jellymail.net"
SENDER = "books@archive-delivery.org"
SUBJECT = "Atlas Shrugged by Ayn Rand (epub)"


def get_mx_records(domain):
    """Get MX records for a domain"""
    try:
        answers = dns.resolver.resolve(domain, 'MX')
        mx_records = [(r.preference, str(r.exchange).rstrip('.')) for r in answers]
        return sorted(mx_records, key=lambda x: x[0])
    except Exception as e:
        print(f"DNS lookup failed: {e}")
        return []


def send_direct_smtp(mx_host, recipient, sender, subject, body, attachment_path):
    """Send email directly to MX server"""
    msg = MIMEMultipart()
    msg['From'] = sender
    msg['To'] = recipient
    msg['Subject'] = subject

    msg.attach(MIMEText(body, 'plain'))

    # Attach the epub
    with open(attachment_path, 'rb') as f:
        part = MIMEBase('application', 'epub+zip')
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', 'attachment', filename=os.path.basename(attachment_path))
        msg.attach(part)

    try:
        print(f"Connecting to {mx_host}:25...")
        with smtplib.SMTP(mx_host, 25, timeout=30) as smtp:
            smtp.ehlo("localhost")
            smtp.sendmail(sender, recipient, msg.as_string())
            print(f"Email sent successfully to {mx_host}!")
            return True
    except smtplib.SMTPRecipientsRefused as e:
        print(f"Recipients refused: {e}")
    except smtplib.SMTPSenderRefused as e:
        print(f"Sender refused: {e}")
    except smtplib.SMTPDataError as e:
        print(f"Data error: {e}")
    except socket.timeout:
        print(f"Connection timeout to {mx_host}")
    except ConnectionRefusedError:
        print(f"Connection refused by {mx_host}")
    except Exception as e:
        print(f"Error: {e}")
    return False


def main():
    domain = RECIPIENT.split('@')[1]
    print(f"Looking up MX records for {domain}...")

    mx_records = get_mx_records(domain)

    if not mx_records:
        print("No MX records found. Trying domain directly...")
        mx_records = [(10, domain)]

    print(f"Found MX records: {mx_records}")

    body = """Hello,

Please find attached Atlas Shrugged by Ayn Rand in epub format.

This email was sent automatically by a book delivery service.

Enjoy the book!
"""

    for priority, mx_host in mx_records:
        print(f"\nTrying MX server: {mx_host} (priority {priority})...")
        if send_direct_smtp(mx_host, RECIPIENT, SENDER, SUBJECT, body, EPUB_PATH):
            return True

    print("\nDirect SMTP delivery failed.")
    return False


if __name__ == "__main__":
    import sys
    # Install dnspython if needed
    try:
        import dns.resolver
    except ImportError:
        os.system("pip install dnspython")
        import dns.resolver

    success = main()
    sys.exit(0 if success else 1)
