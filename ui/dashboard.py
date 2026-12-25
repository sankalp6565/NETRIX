
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.layout import Layout
from rich.live import Live
from rich.text import Text
from rich.align import Align
from rich import box
from datetime import datetime
import time

console = Console()

def create_dashboard():
    layout = Layout()

    layout.split_column(
        Layout(name="header", size=5),
        Layout(name="stats", size=9),
        Layout(name="middle", ratio=1),
        Layout(name="footer", size=3)
    )

    layout["middle"].split_row(
        Layout(name="network", ratio=2),
        Layout(name="security", ratio=1)
    )

    # HEADER
    header = Text()
    header.append("NETRIX", style="bold cyan")
    header.append("  |  NETWORK INTELLIGENCE SYSTEM", style="bold white")
    header.append("\nADVANCED NETWORK SECURITY MONITOR", style="dim cyan")
    header.append(
        f"\n{datetime.now().strftime('%d-%m-%Y  %H:%M:%S')}",
        style="green"
    )

    layout["header"].update(
        Panel(Align.center(header), border_style="cyan")
    )

    # STATISTICS
    stats = Table(
        expand=True,
        box=box.ROUNDED,
        border_style="bright_blue"
    )

    stats.add_column("METRIC", style="cyan")
    stats.add_column("VALUE", style="bold white")
    stats.add_column("STATUS", style="green")

    stats.add_row("Total Packets", "0", "MONITORING")
    stats.add_row("Total Bytes", "0", "MONITORING")
    stats.add_row("Current PPS", "0", "ACTIVE")
    stats.add_row("Peak PPS", "0", "ACTIVE")

    layout["stats"].update(
        Panel(stats, title="[bold cyan]NETWORK STATISTICS[/]",
              border_style="blue")
    )

    # NETWORK
    network = Table(expand=True, box=box.SIMPLE)
    network.add_column("PROTOCOL", style="cyan")
    network.add_column("PACKETS", justify="right")
    network.add_column("DISTRIBUTION", justify="right")

    network.add_row("TCP", "0", "0%")
    network.add_row("UDP", "0", "0%")
    network.add_row("IPv6", "0", "0%")

    layout["network"].update(
        Panel(network, title="[bold cyan]PROTOCOL ANALYTICS[/]",
              border_style="cyan")
    )

    # SECURITY
    security = Table.grid(padding=1)
    security.add_column(style="cyan")
    security.add_column(style="bold green")

    security.add_row("Packet Capture", "ACTIVE")
    security.add_row("Traffic Analyzer", "ACTIVE")
    security.add_row("DoS Detection", "ACTIVE")
    security.add_row("DDoS Detection", "ACTIVE")

    layout["security"].update(
        Panel(security, title="[bold cyan]SECURITY STATUS[/]",
              border_style="green")
    )

    # FOOTER
    layout["footer"].update(
        Panel(
            Align.center(
                "[bold green]NETRIX SYSTEM READY[/]  |  "
                "[dim]Press CTRL+C to exit[/]"
            ),
            border_style="bright_blue"
        )
    )

    return layout


def run_dashboard():
    try:
        with Live(
            create_dashboard(),
            console=console,
            refresh_per_second=2,
            screen=True
        ) as live:

            while True:
                live.update(create_dashboard())
                time.sleep(1)

    except KeyboardInterrupt:
        console.print(
            "\n[bold cyan]NETRIX dashboard closed.[/]"
        )


if __name__ == "__main__":
    run_dashboard()
