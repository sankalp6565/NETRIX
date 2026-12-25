
from scapy.all import sniff

from modules.traffic_analyzer import TrafficAnalyzer
from modules.dos_detector import DoSDetector
from modules.ddos_detector import DDoSDetector
from core.historical_analytics import HistoricalAnalytics


class NetworkMonitor:

    def __init__(self):

        self.analyzer = TrafficAnalyzer()
        self.dos_detector = DoSDetector()
        self.ddos_detector = None

        # Historical traffic database
        self.history = HistoricalAnalytics()

        self.running = False

    def process_packet(self, packet):

        # Process packet through traffic analyzer
        self.analyzer.process_packet(packet)

        # Process packet through DDoS detector
        if self.ddos_detector:

            alert = self.ddos_detector.process_packet(packet)

            if alert:
                print("\n" + "=" * 50)
                print("NETRIX DISTRIBUTED TRAFFIC ALERT")
                print("=" * 50)
                print(alert)

    def start(self, interface):

        self.running = True

        # Initialize DDoS detector
        self.ddos_detector = DDoSDetector(interface)

        print("\n" + "=" * 55)
        print("          NETRIX SECURITY MONITOR")
        print("=" * 55)

        print(f"Interface          : {interface}")
        print("Packet Capture     : ACTIVE")
        print("Traffic Analyzer   : ACTIVE")
        print("DoS Detection      : ACTIVE")
        print("DDoS Detection     : ACTIVE")
        print("Historical Analytics: ACTIVE")

        print("\nPress CTRL+C to stop monitoring.\n")

        try:

            while self.running:

                # Capture network packets
                sniff(
                    iface=interface,
                    prn=self.process_packet,
                    store=False,
                    timeout=1
                )

                if not self.running:
                    break

                # Calculate traffic rates
                pps, bps = self.analyzer.calculate_rates()

                # Save historical traffic data
                self.history.record_sample(
                    pps,
                    bps,
                    self.analyzer.total_packets,
                    self.analyzer.total_bytes
                )

                # Run DoS detection
                dos_result = self.dos_detector.analyze(pps)

                # Display traffic statistics
                self.analyzer.show_live_statistics()

                # Display DoS detection status
                self.dos_detector.show_status(dos_result)

                # Display DDoS statistics
                ddos_stats = self.ddos_detector.get_statistics()

                print("\n===== NETRIX DDoS MONITOR =====")

                print(
                    f"Observed packets : "
                    f"{ddos_stats['observed_packets']}"
                )

                print(
                    f"Unique sources   : "
                    f"{ddos_stats['unique_sources']}"
                )

                print(
                    f"DDoS alerts      : "
                    f"{ddos_stats['alerts_generated']}"
                )

        except KeyboardInterrupt:

            print("\nMonitoring interrupted.")

        finally:

            self.running = False

            self.history.close()

            print("\n" + "=" * 55)
            print("          NETRIX SESSION SUMMARY")
            print("=" * 55)

            # Final traffic report
            self.analyzer.show_final_report()

            print(
                f"\nDoS alerts generated: "
                f"{self.dos_detector.alert_count}"
            )

            if self.ddos_detector:
                print(
                    f"DDoS alerts generated: "
                    f"{self.ddos_detector.alert_count}"
                )

            print("\nHistorical traffic saved successfully.")
            print("\nNETRIX monitoring session ended.")


def main():

    print("\nNETRIX - NETWORK INTELLIGENCE SYSTEM")

    interface = input(
        "Enter your network interface: "
    ).strip()

    if not interface:

        print("Interface cannot be empty.")
        return

    monitor = NetworkMonitor()
    monitor.start(interface)


if __name__ == "__main__":

    main()
