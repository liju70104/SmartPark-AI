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



# PREMIUM SMARTPARK OTP EMAIL

def smartpark_otp_html(otp):

    from html import escape

    code = escape(str(otp))

    return f"""
<!DOCTYPE html>
<html lang="en">

<body style="margin:0;padding:0;background-color:#e9eff5;font-family:Arial,sans-serif;">

<table role="presentation" width="100%" cellspacing="0" cellpadding="0"
       style="background-color:#e9eff5;">

<tr>
<td align="center" style="padding:24px 12px;">

<table role="presentation" width="100%" cellspacing="0" cellpadding="0"
       style="max-width:580px;background-color:#101b2d;border-radius:18px;overflow:hidden;">

<!-- BRAND HEADER -->

<tr>
<td align="center"
    style="padding:28px;background-color:#102b40;border-bottom:3px solid #49d6df;">

<img src="https://smartpark-ai-u5zh.onrender.com/static/images/smartpark-logo.png"
     width="64" height="64" alt="SmartPark Logo"
     style="display:block;margin:0 auto 14px;border-radius:14px;">

<h1 style="margin:0;color:#ffffff;font-size:28px;">

Smart<span style="color:#49d6df;">Park</span> AI

</h1>

<p style="margin:10px 0 0;color:#9cb9cb;font-size:10px;letter-spacing:2px;">

INTELLIGENT PARKING AUTOMATION

</p>

</td>
</tr>

<!-- SECURITY HEADER -->

<tr>
<td align="center" style="padding:32px 24px 16px;">

<div style="display:inline-block;background-color:#163a4a;
            border:1px solid #347583;border-radius:50%;
            padding:22px;font-size:36px;">

&#128274;

</div>

<p style="color:#49d6df;font-size:11px;letter-spacing:2px;margin:22px 0 12px;">

SECURE ACCOUNT VERIFICATION

</p>

<h2 style="color:#f1f6ff;font-size:27px;margin:0 0 16px;">

Verify your identity

</h2>

<p style="color:#a7b9cc;font-size:15px;line-height:1.7;margin:0;">

Use the verification code below to securely
continue to your SmartPark account.

</p>

</td>
</tr>

<!-- OTP CARD -->

<tr>
<td style="padding:12px 24px 24px;">

<table role="presentation" width="100%" cellspacing="0" cellpadding="0"
       style="background-color:#142c3e;border:1px solid #347583;border-radius:14px;">

<tr>
<td align="center" style="padding:26px 12px;">

<p style="color:#8fe0e4;font-size:11px;letter-spacing:2px;margin:0 0 18px;">

YOUR ONE-TIME PASSWORD

</p>

<div style="font-family:Consolas,'Courier New',monospace;
            color:#65e6e5;font-size:36px;font-weight:bold;letter-spacing:5px;
            line-height:1.5;">

{code}

</div>

<p style="color:#ffd180;font-size:13px;margin:18px 0 0;">

&#9201; Expires in 5 minutes

</p>

</td>
</tr>

</table>

</td>
</tr>

<!-- SECURITY NOTICE -->

<tr>
<td style="padding:0 24px 28px;">

<div style="background-color:#18283c;border-left:3px solid #49d6df;
            padding:18px;border-radius:8px;">

<p style="color:#eef6ff;font-size:14px;font-weight:bold;margin:0 0 10px;">

&#128737; Your security matters

</p>

<p style="color:#a7b9cc;font-size:13px;line-height:1.7;margin:0;">

Never share this verification code with anyone.
If you did not request this code, you can safely ignore this email.

</p>

</div>

</td>
</tr>

<!-- FOOTER -->

<tr>
<td align="center"
    style="background-color:#0b1422;padding:25px 18px;border-top:1px solid #25394b;">

<p style="color:#49d6df;font-size:14px;font-weight:bold;margin:0 0 10px;">

SmartPark AI

</p>

<p style="color:#8299af;font-size:12px;margin:0 0 12px;">

Intelligent Parking. Secure Access.

</p>

<p style="color:#8299af;font-size:11px;margin:0;">

&copy; 2027 SmartPark AI. All rights reserved.

</p>

<p style="color:#8299af;font-size:10px;margin:12px 0 0;">

This is an automated security notification.

</p>

</td>
</tr>

</table>

</td>
</tr>

</table>

</body>
</html>
"""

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
        "htmlContent": smartpark_otp_html(otp)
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