
import json
import os
from datetime import datetime


class AlertManager:

    def __init__(self, filename="database/alerts.json"):
        self.filename = filename

        os.makedirs(
            os.path.dirname(self.filename),
            exist_ok=True
        )

        if not os.path.exists(self.filename):
            with open(self.filename, "w") as file:
                json.dump([], file)

    def create_alert(
        self,
        message,
        severity="MEDIUM",
        category="NETWORK"
    ):

        alert = {
            "timestamp": datetime.now().isoformat(),
            "severity": severity,
            "category": category,
            "message": message
        }

        with open(self.filename, "r+") as file:
            try:
                alerts = json.load(file)
            except json.JSONDecodeError:
                alerts = []

            alerts.append(alert)

            file.seek(0)
            json.dump(alerts, file, indent=4)
            file.truncate()

        print("\n[NETRIX SECURITY ALERT]")
        print(json.dumps(alert, indent=4))

        return alert

    def get_alerts(self):

        with open(self.filename, "r") as file:
            return json.load(file)
