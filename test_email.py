# ==========================================
# SMARTPARK - REAL EMAIL OTP DELIVERY TEST
# ==========================================

import os
import smtplib

from pathlib import Path
from dotenv import load_dotenv

from security import (
    generate_otp,
    send_email_otp
)


load_dotenv(
    Path(__file__).with_name(".env")
)


print("\n================================")
print(" SMARTPARK EMAIL SECURITY TEST")
print("================================\n")


recipient = os.getenv("SMTP_EMAIL")


if not recipient:

    print("ERROR: SMTP_EMAIL not configured.")

    raise SystemExit(1)


otp = generate_otp()


print("Secure OTP generated.")
print("Sending OTP to project email...")


try:

    send_email_otp(
        recipient,
        otp
    )

    print("\n================================")
    print("EMAIL OTP SENT SUCCESSFULLY")
    print("================================")
    print("Check your Gmail inbox.")
    print("Check Spam folder if necessary.")


except smtplib.SMTPAuthenticationError:

    print("\nAUTHENTICATION FAILED")

    print(
        "Check SMTP email and app password."
    )


except (OSError, smtplib.SMTPException):

    print("\nEMAIL DELIVERY FAILED")

    print(
        "Check internet connection "
        "and SMTP configuration."
    )


except (RuntimeError, ValueError) as error:

    print("\nCONFIGURATION ERROR")

    print(error)