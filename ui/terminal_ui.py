
import time
import random
from datetime import datetime

from rich.console import Console
from rich.live import Live
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.align import Align
from rich import box


console = Console()

CYAN = "bright_cyan"
BLUE = "bright_blue"
GREEN = "bright_green"
RED = "bright_red"
WHITE = "bright_white"
DIM = "bright_black"


class NetrixTerminalUI:

    def __init__(self):
        self.console = Console()
        self.running = False
        self.selected = 0

    def startup(self):

        self.console.clear()

        logo = [
            "███╗   ██╗███████╗████████╗██████╗ ██╗██╗  ██╗",
            "████╗  ██║██╔════╝╚══██╔══╝██╔══██╗██║╚██╗██╔╝",
            "██╔██╗ ██║█████╗     ██║   ██████╔╝██║ ╚███╔╝ ",
            "██║╚██╗██║██╔══╝     ██║   ██╔══██╗██║ ██╔██╗ ",
            "██║ ╚████║███████╗   ██║   ██║  ██║██║██╔╝ ██╗",
            "╚═╝  ╚═══╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚═╝╚═╝  ╚═╝"
        ]

        for line in logo:
            self.console.print(
                line,
                style=f"bold {CYAN}",
                justify="center"
            )
            time.sleep(0.07)

        self.console.print(
            "\nNETWORK INTELLIGENCE & SECURITY MONITOR",
            style=f"bold {WHITE}",
            justify="center"
        )

        self.console.print(
            "Initializing NETRIX environment...",
            style=GREEN,
            justify="center"
        )

        for i in range(21):
            filled = "━" * i
            empty = "─" * (20 - i)

            self.console.print(
                f"\r[{CYAN}]{filled}[/{CYAN}]"
                f"[{DIM}]{empty}[/{DIM}] {i * 5}%",
                end=""
            )
            time.sleep(0.04)

        self.console.print("\n")
        time.sleep(0.5)

    def make_header(self, stats):

        header = Text()

        header.append(" NETRIX ", style="bold bright_cyan")
        header.append("| NETWORK SECURITY CONSOLE\n", style="bold white")

        header.append(
            f" {datetime.now().strftime('%d-%m-%Y  %H:%M:%S')}",
            style="bright_blue"
        )

        header.append("     SYSTEM STATUS: ", style="white")
        header.append("ONLINE", style="bold bright_green")

        header.append(
            f"     INTERFACE: {stats.get('interface', 'N/A')}",
            style="bright_cyan"
        )

        return Panel(
            Align.center(header),
            border_style=CYAN,
            box=box.DOUBLE
        )

    def make_statistics(self, stats):

        table = Table(
            expand=True,
            box=box.ROUNDED,
            border_style=BLUE
        )

        table.add_column("NETWORK METRIC", style=CYAN)
        table.add_column("LIVE VALUE", style=WHITE, justify="right")
        table.add_column("STATUS", justify="center")

        table.add_row(
            "Total Packets",
            f"{stats.get('total_packets', 0):,}",
            "[green]● ACTIVE[/green]"
        )

        table.add_row(
            "Total Bytes",
            f"{stats.get('total_bytes', 0):,}",
            "[green]● ACTIVE[/green]"
        )

        table.add_row(
            "Current PPS",
            f"{stats.get('pps', 0):,.0f}",
            "[green]● LIVE[/green]"
        )

        table.add_row(
            "Current Bandwidth",
            f"{stats.get('bps', 0):,.0f} B/s",
            "[green]● LIVE[/green]"
        )

        table.add_row(
            "Peak PPS",
            f"{stats.get('peak_pps', 0):,.0f}",
            "[cyan]● RECORDED[/cyan]"
        )

        return Panel(
            table,
            title="[bold bright_cyan]NETWORK STATISTICS[/]",
            border_style=BLUE
        )

    def make_protocols(self, stats):

        table = Table(
            expand=True,
            box=box.SIMPLE,
            show_header=True
        )

        table.add_column("PROTOCOL", style=CYAN)
        table.add_column("PACKETS", justify="right")
        table.add_column("DISTRIBUTION", style=GREEN)

        protocols = stats.get("protocols", {})

        total = sum(protocols.values())

        for protocol, count in sorted(
            protocols.items(),
            key=lambda item: item[1],
            reverse=True
        ):

            percentage = (
                (count / total) * 100 if total else 0
            )

            bar = "█" * int(percentage / 5)

            table.add_row(
                protocol,
                str(count),
                f"{bar} {percentage:.1f}%"
            )

        if not protocols:
            table.add_row("No traffic", "0", "Waiting...")

        return Panel(
            table,
            title="[bold bright_cyan]PROTOCOL ANALYSIS[/]",
            border_style=CYAN
        )

    def make_security(self, stats):

        table = Table(
            expand=True,
            box=box.SIMPLE
        )

        table.add_column("SECURITY MODULE", style=CYAN)
        table.add_column("STATUS", justify="right")

        table.add_row(
            "Packet Capture",
            "[green]● ACTIVE[/green]"
        )

        table.add_row(
            "Traffic Analyzer",
            "[green]● ACTIVE[/green]"
        )

        dos = stats.get("dos_status", "LEARNING")
        ddos = stats.get("ddos_status", "MONITORING")

        dos_style = "green" if dos == "NORMAL" else "yellow"

        table.add_row(
            "DoS Detection",
            f"[{dos_style}]● {dos}[/{dos_style}]"
        )

        table.add_row(
            "DDoS Detection",
            f"[green]● {ddos}[/green]"
        )

        table.add_row(
            "Security Alerts",
            str(stats.get("alerts", 0))
        )

        return Panel(
            table,
            title="[bold bright_cyan]SECURITY CENTER[/]",
            border_style=GREEN
        )

    def make_footer(self):

        footer = Text()

        footer.append(" [Q] ", style="bold bright_red")
        footer.append("EXIT     ", style=WHITE)

        footer.append("[R] ", style="bold bright_cyan")
        footer.append("REFRESH     ", style=WHITE)

        footer.append("[CTRL+C] ", style="bold yellow")
        footer.append("INTERRUPT     ", style=WHITE)

        footer.append("NETRIX v1.0", style="bright_blue")

        return Panel(
            Align.center(footer),
            border_style=CYAN,
            box=box.DOUBLE
        )

    def render(self, stats):

        layout = Layout()

        layout.split_column(
            Layout(name="header", size=5),
            Layout(name="main", ratio=1),
            Layout(name="footer", size=3)
        )

        layout["main"].split_row(
            Layout(name="left", ratio=3),
            Layout(name="right", ratio=2)
        )

        layout["left"].split_column(
            Layout(name="statistics", ratio=3),
            Layout(name="protocols", ratio=2)
        )

        layout["right"].update(
            self.make_security(stats)
        )

        layout["header"].update(
            self.make_header(stats)
        )

        layout["statistics"].update(
            self.make_statistics(stats)
        )

        layout["protocols"].update(
            self.make_protocols(stats)
        )

        layout["footer"].update(
            self.make_footer()
        )

        return layout

    def run(self, get_snapshot):

        self.startup()
        self.running = True

        try:
            with Live(
                console=self.console,
                refresh_per_second=4,
                screen=True
            ) as live:

                while self.running:

                    stats = get_snapshot()

                    live.update(self.render(stats))

                    time.sleep(0.5)

        except KeyboardInterrupt:
            pass

        finally:
            self.running = False
            self.console.clear()

            self.console.print(
                "\nNETRIX SESSION CLOSED",
                style=f"bold {CYAN}",
                justify="center"
            )
