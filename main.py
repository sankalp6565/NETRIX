
import threading
import time

from core.packet_capture import NetworkMonitor
from ui.terminal_ui import NetrixTerminalUI
from reports.text_report import generate_report


def main():
    interface = "eth0"

    monitor = NetworkMonitor()
    dashboard = NetrixTerminalUI()

    # Start packet capture in the background
    capture_thread = threading.Thread(
        target=monitor.start,
        args=(interface,),
        daemon=True
    )

    capture_thread.start()
    time.sleep(1)

    def get_snapshot():
        analyzer = monitor.analyzer

        pps, bps = analyzer.calculate_rates()

        protocols = dict(analyzer.protocols)

        ddos_stats = {}

        if monitor.ddos_detector:
            ddos_stats = monitor.ddos_detector.get_statistics()

        return {
            "interface": interface,
            "total_packets": analyzer.total_packets,
            "total_bytes": analyzer.total_bytes,
            "pps": pps,
            "bps": bps,
            "peak_pps": analyzer.peak_pps,
            "protocols": protocols,
            "dos_status": "NORMAL",
            "ddos_status": "MONITORING",
            "alerts": ddos_stats.get(
                "alerts_generated", 0
            ),
        }

    try:
        dashboard.run(get_snapshot)

    except KeyboardInterrupt:
        print("\nStopping NETRIX...")

    finally:
        monitor.running = False
        capture_thread.join(timeout=3)

        try:
            report_path = generate_report(monitor, interface)
            print(f"\nNETRIX report saved: {report_path}")
        except Exception as error:
            print(f"Report generation failed: {error}")
        finally:
            monitor.history.close()


if __name__ == "__main__":
    main()
