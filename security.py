import os
import ssl
import smtplib
import secrets
import hashlib
import hmac

import requests

from email.message import EmailMessage
from flask import current_app


# SECURITY CONFIGURATION

OTP_EXPIRY = 300
MAX_OTP_ATTEMPTS = 5
OTP_RESEND_COOLDOWN = 60


# SECURE OTP GENERATION

def generate_otp():

    return f"{secrets.randbelow(1000000):06d}"


# OTP HASHING

def hash_otp(challenge_id, otp):

    secret = current_app.secret_key

    if isinstance(secret, str):
        secret = secret.encode("utf-8")

    message = f"{challenge_id}:{otp}".encode("utf-8")

    return hmac.new(
        secret,
        message,
        hashlib.sha256
    ).hexdigest()


# OTP VALIDATION

def verify_otp(challenge_id, entered_otp, stored_hash):

    if (
        len(entered_otp) != 6
        or not entered_otp.isascii()
        or not entered_otp.isdigit()
    ):
        return False

    calculated_hash = hash_otp(
        challenge_id,
        entered_otp
    )

    return hmac.compare_digest(
        calculated_hash,
        stored_hash
    )


# REAL EMAIL OTP DELIVERY


def send_email_otp(recipient, otp):

    provider = os.getenv(
        "EMAIL_PROVIDER", "smtp"
    ).strip().lower()

    if provider == "smtp":
        return send_smtp_otp(recipient, otp)

    if provider != "brevo":
        raise RuntimeError("Unsupported email provider.")

    api_key = os.getenv("BREVO_API_KEY")
    sender_email = os.getenv("BREVO_SENDER_EMAIL")
    sender_name = os.getenv(
        "BREVO_SENDER_NAME", "SmartPark AI"
    )

    if not api_key or not sender_email:
        raise RuntimeError("Brevo configuration missing.")

    payload = {
        "sender": {
            "name": sender_name,
            "email": sender_email
        },
        "to": [
            {"email": recipient}
        ],
        "subject": "SmartPark Security Verification",
        "textContent": (
            f"Your SmartPark verification code is: {otp}\n\n"
            "This code expires in 5 minutes.\n"
            "Never share this code with anyone."
        )
    }

    try:
        response = requests.post(
            "https://api.brevo.com/v3/smtp/email",
            headers={
                "api-key": api_key,
                "accept": "application/json",
                "content-type": "application/json"
            },
            json=payload,
            timeout=15,
            allow_redirects=False
        )

        if response.status_code != 201:
            raise RuntimeError(
                f"Brevo email delivery failed: HTTP {response.status_code}"
            )

        print("[EMAIL] Brevo accepted OTP email")

    except requests.RequestException:
        raise RuntimeError(
            "Brevo email service unavailable."
        ) from None


def send_smtp_otp(recipient, otp):


    smtp_host = os.getenv("SMTP_HOST")

    smtp_port = int(
        os.getenv("SMTP_PORT", "465")
    )

    smtp_email = os.getenv("SMTP_EMAIL")

    smtp_password = os.getenv("SMTP_PASSWORD")

    if not all([
        smtp_host,
        smtp_email,
        smtp_password
    ]):

        raise RuntimeError(
            "Email verification service is not configured."
        )

    message = EmailMessage()

    message["Subject"] = "SmartPark Security Verification"

    message["From"] = smtp_email

    message["To"] = recipient

    message.set_content(
        f"Your SmartPark verification code is: {otp}\n\n"
        "This code expires in 5 minutes.\n"
        "Do not share this code with anyone.\n\n"
        "If you did not request this code, "
        "you can ignore this email."
    )

    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(
        smtp_host,
        smtp_port,
        context=context,
        timeout=15
    ) as server:

        server.login(
            smtp_email,
            smtp_password
        )

        server.send_message(message)


# REAL CAPTCHA VALIDATION

def verify_captcha(token):

    secret_key = os.getenv(
        "TURNSTILE_SECRET_KEY"
    )

    expected_hostname = os.getenv(
        "TURNSTILE_HOSTNAME",
        "127.0.0.1"
    )

    expected_action = "smartpark_auth"

    if not secret_key:

        print("[CAPTCHA ERROR] Secret key missing")

        return False

    if not token:

        print("[CAPTCHA ERROR] Token missing")

        return False

    if len(token) > 2048:

        print("[CAPTCHA ERROR] Invalid token length")

        return False

    try:

        response = requests.post(

            "https://challenges.cloudflare.com/"
            "turnstile/v0/siteverify",

            data={
                "secret": secret_key,
                "response": token
            },

            timeout=10

        )

        response.raise_for_status()

        data = response.json()

        # CAPTCHA DEBUG INFORMATION

        print("\n========== SMARTPARK CAPTCHA DEBUG ==========")

        print("Success:", data.get("success"))

        print("Received Hostname:", data.get("hostname"))

        print("Expected Hostname:", expected_hostname)

        print("Received Action:", data.get("action"))

        print("Expected Action:", expected_action)

        print("Error Codes:", data.get("error-codes"))

        print("============================================\n")

        # STRICT SECURITY VALIDATION

        is_valid = (

            data.get("success") is True

            and data.get("hostname") == expected_hostname

            and data.get("action") == expected_action

        )

        if is_valid:

            print("[CAPTCHA] Verification successful")

        else:

            print("[CAPTCHA] Verification failed")

        return is_valid

    except requests.RequestException:

        print("[CAPTCHA ERROR] Cloudflare API request failed")

        return False

    except ValueError:

        print("[CAPTCHA ERROR] Invalid API response")

        return False