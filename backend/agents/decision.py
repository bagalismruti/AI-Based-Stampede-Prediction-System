def decide_action(risk):
    if risk == "CRITICAL":
        return {
            "entry": "CLOSED",
            "exit": "OPEN",
            "alert": True
        }
    elif risk == "WARNING":
        return {
            "entry": "OPEN",
            "exit": "OPEN",
            "alert": False
        }
    else:
        return {
            "entry": "OPEN",
            "exit": "OPEN",
            "alert": False
        }