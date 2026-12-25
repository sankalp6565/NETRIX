
from collections import deque, Counter
import time
import ipaddress
import psutil

from scapy.all import IP, IPv6
from alerts.alert_manager import AlertManager


class DDoSDetector:

    def __init__(
        self,
        interface,
        window_seconds=10,
        minimum_packets=100,
        minimum_sources=20,
        cooldown=60
    ):

        self.interface = interface
        self.window_seconds = window_seconds
        self.minimum_packets = minimum_packets
        self.minimum_sources = minimum_sources
        self.cooldown = cooldown

        self.packets = deque()
        self.last_alert_time = 0
        self.alert_count = 0

        self.alert_manager = AlertManager()

        # Identify local interface addresses
        self.local_addresses = set()

        addresses = psutil.net_if_addrs().get(interface, [])

        for address in addresses:

            try:
                parsed = ipaddress.ip_interface(
                    address.address
                )

                self.local_addresses.add(
                    str(parsed.ip)
                )

            except ValueError:
                continue

    def process_packet(self, packet):

        source = None
        destination = None

        # IPv4 packet
        if IP in packet:

            source = packet[IP].src
            destination = packet[IP].dst

        # IPv6 packet
        elif IPv6 in packet:

            source = packet[IPv6].src
            destination = packet[IPv6].dst

        if not source or not destination:
            return None

        # Analyze inbound traffic addressed to this host
        if destination not in self.local_addresses:
            return None

        now = time.monotonic()

        self.packets.append((now, source))

        # Remove observations outside the analysis window
        while self.packets:

            packet_time, _ = self.packets[0]

            if now - packet_time > self.window_seconds:
                self.packets.popleft()

            else:
                break

        total = len(self.packets)

        if total < self.minimum_packets:
            return None

        # Count unique source addresses
        source_counts = Counter(
            address
            for _, address in self.packets
        )

        unique_sources = len(source_counts)

        largest_source_share = (
            max(source_counts.values()) / total
        )

        # Identify distributed traffic patterns
        distributed_pattern = (
            unique_sources >= self.minimum_sources
            and largest_source_share <= 0.50
        )

        if not distributed_pattern:
            return None

        # Apply alert cooldown
        if now - self.last_alert_time < self.cooldown:
            return None

        self.last_alert_time = now
        self.alert_count += 1

        # Generate security alert
        message = (
            "Distributed inbound traffic pattern requires investigation. "
            f"Packets: {total}, "
            f"Unique sources: {unique_sources}, "
            f"Largest source share: "
            f"{largest_source_share * 100:.2f}%"
        )

        alert = self.alert_manager.create_alert(
            message=message,
            severity="HIGH",
            category="POSSIBLE_DDOS"
        )

        # Attach detection statistics
        alert["analysis_window_seconds"] = self.window_seconds
        alert["observed_packets"] = total
        alert["unique_sources"] = unique_sources

        alert["largest_source_share"] = round(
            largest_source_share * 100, 2
        )

        return alert

    def get_statistics(self):

        return {
            "observed_packets": len(self.packets),

            "unique_sources": len({
                source
                for _, source in self.packets
            }),

            "alerts_generated": self.alert_count
        }
