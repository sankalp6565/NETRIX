
from collections import deque
from statistics import median
from datetime import datetime
import time

from alerts.alert_manager import AlertManager


class DoSDetector:

    def __init__(
        self,
        warmup_samples=30,
        minimum_pps=1000,
        consecutive_windows=3,
        cooldown=30
    ):
        self.baseline = deque(maxlen=60)
        self.warmup_samples = warmup_samples
        self.minimum_pps = minimum_pps
        self.consecutive_windows = consecutive_windows
        self.cooldown = cooldown

        self.suspicious_windows = 0
        self.last_alert_time = 0
        self.alert_count = 0

        self.alert_manager = AlertManager()

    def get_threshold(self):

        if len(self.baseline) < self.warmup_samples:
            return None

        typical = median(self.baseline)

        deviations = [
            abs(value - typical)
            for value in self.baseline
        ]

        mad = median(deviations)

        return max(
            self.minimum_pps,
            typical * 3,
            typical + (6 * mad)
        )

    def analyze(self, pps):

        current_time = time.monotonic()
        threshold = self.get_threshold()

        if threshold is None:
            self.baseline.append(pps)

            return {
                "status": "LEARNING",
                "alert": None,
                "threshold": None
            }

        if pps > threshold:
            self.suspicious_windows += 1
        else:
            self.suspicious_windows = 0
            self.baseline.append(pps)

        if self.suspicious_windows >= self.consecutive_windows:

            if current_time - self.last_alert_time >= self.cooldown:

                self.last_alert_time = current_time
                self.alert_count += 1

                message = (
                    "Abnormal packet-rate activity detected"
                )

                alert = self.alert_manager.create_alert(
                    message=message,
                    severity="HIGH",
                    category="POSSIBLE_DOS"
                )

                alert["observed_pps"] = pps
                alert["threshold_pps"] = round(threshold)

                self.suspicious_windows = 0

                return {
                    "status": "SUSPICIOUS",
                    "alert": alert,
                    "threshold": threshold
                }

        return {
            "status": (
                "NORMAL" if pps <= threshold else "OBSERVING"
            ),
            "alert": None,
            "threshold": threshold
        }

    def show_status(self, result):

        print("\n===== NETRIX DoS DETECTOR =====")
        print(f"Detection status: {result['status']}")

        if result["threshold"] is None:
            print("Learning normal traffic baseline...")
        else:
            print(
                f"Detection threshold: "
                f"{result['threshold']:.0f} PPS"
            )

        if result["alert"]:
            print("\n!!! SECURITY ALERT !!!")
            print(result["alert"])
