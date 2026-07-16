import time
from backend.utils.alert import send_sms_alert

last_alert_time = 0
previous_people = 0

ALERT_COOLDOWN = 30   # seconds
GROWTH_THRESHOLD = 5  # 🔥 change sensitivity (people increase)


def trigger_actions(decision, people=0):
    """
    Action Agent:
    - Sends alert if CRITICAL
    - Sends alert if crowd increases rapidly
    """

    global last_alert_time, previous_people

    current_time = time.time()

    # =========================
    # 🚨 CONDITION 1: CRITICAL RISK
    # =========================
    if decision.get("alert", False):

        if current_time - last_alert_time > ALERT_COOLDOWN:
            print("🚨 CRITICAL ALERT TRIGGERED")

            send_sms_alert(
                risk_level="CRITICAL",
                people_count=people
            )

            last_alert_time = current_time

    # =========================
    # 📈 CONDITION 2: CROWD INCREASE
    # =========================
    elif people - previous_people >= GROWTH_THRESHOLD:

        if current_time - last_alert_time > ALERT_COOLDOWN:
            print("⚠️ CROWD INCREASING ALERT")

            send_sms_alert(
                risk_level="WARNING",
                people_count=people
            )

            last_alert_time = current_time

    # 🔹 Update previous count
    previous_people = people