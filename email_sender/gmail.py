"""
Send the .pptx report via Gmail SMTP using an App Password.

Setup (one-time):
  1. Enable 2-Step Verification on your Google Account.
  2. Go to myaccount.google.com → Security → App passwords.
  3. Create an App Password for "Mail" and paste into GMAIL_APP_PASSWORD in .env.
"""
import logging
import smtplib
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from config import GMAIL_ADDRESS, GMAIL_APP_PASSWORD, RECIPIENT_EMAIL

logger = logging.getLogger(__name__)

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465


def send_report(
    attachment_path: str,
    recipient: str | None = None,
    subject: str | None = None,
    body: str | None = None,
) -> bool:
    """
    Send the generated .pptx report as an email attachment via Gmail SMTP.

    Args:
        attachment_path: Path to the .pptx file.
        recipient:       Override the RECIPIENT_EMAIL env var.
        subject:         Override default subject line.
        body:            Override default email body text.

    Returns:
        True on success, False on failure.
    """
    to_addr = recipient or RECIPIENT_EMAIL
    if not to_addr:
        logger.error("No recipient email configured. Set RECIPIENT_EMAIL in .env.")
        return False
    if not GMAIL_ADDRESS or not GMAIL_APP_PASSWORD:
        logger.error("Gmail credentials not configured. Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env.")
        return False

    path = Path(attachment_path)
    if not path.exists():
        logger.error("Attachment not found: %s", attachment_path)
        return False

    from datetime import date
    today = date.today().strftime("%B %Y")

    default_subject = f"Landscaping Industry Web Design Report — {today}"
    default_body = f"""\
Hi,

Please find attached the latest Landscaping Industry Web Design Report for {today}.

This report covers:
  • Color palette trends across 150+ landscaping websites
  • Feature adoption rates (booking forms, galleries, live chat, and more)
  • Technology stack breakdown (WordPress, Wix, Squarespace, etc.)
  • Typography and navigation patterns
  • Top CTA button copy used across the industry
  • Opportunity gaps and actionable design recommendations

The report was generated automatically by the Striker landscaping design intelligence tool.

Best regards,
Striker Automation
"""

    msg = MIMEMultipart()
    msg["From"] = GMAIL_ADDRESS
    msg["To"] = to_addr
    msg["Subject"] = subject or default_subject
    msg.attach(MIMEText(body or default_body, "plain"))

    # Attach the .pptx file
    with open(attachment_path, "rb") as f:
        part = MIMEBase("application", "vnd.openxmlformats-officedocument.presentationml.presentation")
        part.set_payload(f.read())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", f'attachment; filename="{path.name}"')
    msg.attach(part)

    try:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=30) as server:
            server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
            server.send_message(msg)
        logger.info("Report emailed successfully to %s", to_addr)
        return True
    except smtplib.SMTPAuthenticationError:
        logger.error(
            "Gmail authentication failed. Make sure GMAIL_APP_PASSWORD is a valid App Password "
            "(not your regular Gmail password). See .env.example for setup instructions."
        )
        return False
    except smtplib.SMTPException as exc:
        logger.error("SMTP error: %s", exc)
        return False
    except Exception as exc:
        logger.error("Unexpected error sending email: %s", exc)
        return False
