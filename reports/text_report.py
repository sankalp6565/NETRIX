from pathlib import Path
from datetime import datetime
from alerts.alert_manager import AlertManager


def generate_report(monitor, interface):
    analyzer = monitor.analyzer
    pps, bps = analyzer.calculate_rates()

    ddos = monitor.ddos_detector
    ddos_stats = ddos.get_statistics() if ddos else {}

    dos = monitor.dos_detector

    try:
        alerts = AlertManager().get_alerts()
    except Exception:
        alerts = []

    try:
        history = monitor.history.get_recent_samples(10)
    except Exception:
        history = []

    now = datetime.now()
    folder = Path("reports")
    folder.mkdir(exist_ok=True)

    filename = folder / f"NETRIX_Report_{now:%Y-%m-%d_%H-%M-%S}.txt"

    lines = [
        "=" * 55,
        "             NETRIX SECURITY REPORT",
        "=" * 55,
        f"Generated: {now.isoformat(timespec='seconds')}",
        f"Interface: {interface}",
        "",
        "NETWORK STATISTICS",
        "-" * 55,
        f"Total packets:       {analyzer.total_packets}",
        f"Total bytes:         {analyzer.total_bytes}",
        f"Current PPS:         {pps}",
        f"Current bandwidth:   {bps} bytes/sec",
        f"Peak PPS:            {analyzer.peak_pps}",
        "",
        "PROTOCOL DISTRIBUTION",
        "-" * 55,
    ]

    for protocol, count in analyzer.protocols.most_common():
        lines.append(f"{protocol}: {count}")

    lines += [
        "",
        "DETECTION STATISTICS",
        "-" * 55,
        f"DoS alerts generated:  {dos.alert_count}",
        f"DDoS statistics:       {ddos_stats}",
        "",
        "SECURITY ALERTS",
        "-" * 55,
    ]

    if alerts:
        for alert in alerts:
            lines.append(str(alert))
    else:
        lines.append("No saved security alerts.")

    lines += [
        "",
        "RECENT HISTORICAL RECORDS",
        "-" * 55,
    ]

    if history:
        for record in history:
            lines.append(str(record))
    else:
        lines.append("No historical records available.")

    lines += ["", "=" * 55, "END OF REPORT", "=" * 55]

    filename.write_text("\n".join(lines), encoding="utf-8")
    return filename
