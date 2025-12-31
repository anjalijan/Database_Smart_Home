import smtplib
from email.mime.text import MIMEText

SMTP_SERVER = "smtp4dev"  # Use "localhost" if testing without Docker
SMTP_PORT = 25
SENDER_EMAIL = "noreply@government-notifications.com"

def send_email(recipient_email: str, subject: str, body: str):
    """
    Send an email to the recipient.
    """
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = recipient_email

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.sendmail(SENDER_EMAIL, [recipient_email], msg.as_string())
            print(f"Email sent to {recipient_email}: {subject}")
    except Exception as e:
        print(f"Failed to send email to {recipient_email}: {e}")
