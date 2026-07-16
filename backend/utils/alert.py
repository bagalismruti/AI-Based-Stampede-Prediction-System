import time

# 🔹 Enable / Disable SMS
ENABLE_SMS = True   # Set False if you want to test without sending

# 🔹 Twilio Credentials (PUT YOURS HERE)
ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
FROM_NUMBER = os.getenv("TWILIO_FROM_NUMBER")
TO_NUMBER = os.getenv("TWILIO_TO_NUMBER")

# 🔹 Cooldown (avoid spam)
ALERT_COOLDOWN = 30  # seconds

# 🔹 Internal state
last_alert_time = 0


def send_sms_alert(risk_level="CRITICAL", people_count=0):
    """
    Sends SMS alert when risk is CRITICAL.
    Includes cooldown + error handling.
    """

    global last_alert_time

    current_time = time.time()

    # 🔴 Cooldown check
    if current_time - last_alert_time < ALERT_COOLDOWN:
        print("⏳ Alert skipped (cooldown active)")
        return

    last_alert_time = current_time

    # 🔹 Message content
    message_body = (
        f"🚨 ALERT: Stampede Risk Detected!\n"
        f"Risk Level: {risk_level}\n"
        f"People Count: {people_count}\n"
        f"Take immediate action!"
    )

    # 🔹 If SMS disabled → just print
    if not ENABLE_SMS:
        print("📢 (SMS Disabled) →", message_body)
        return

    # 🔹 Send via Twilio
    try:
        from twilio.rest import Client

        client = Client(ACCOUNT_SID, AUTH_TOKEN)

        message = client.messages.create(
            body=message_body,
            from_=FROM_NUMBER,
            to=TO_NUMBER
        )

        print(f"✅ SMS sent successfully | SID: {message.sid}")

    except Exception as e:
        print("❌ SMS sending failed:", str(e))