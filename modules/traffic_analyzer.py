
from scapy.all import IP, IPv6, TCP, UDP, ICMP, ARP
from collections import Counter, deque
from datetime import datetime
import time


class TrafficAnalyzer:

    def __init__(self):
        self.total_packets = 0
        self.total_bytes = 0
        self.protocols = Counter()

        # Store packet timestamps and sizes
        self.recent_packets = deque()

        self.peak_pps = 0
        self.last_report = 0

    def identify_protocol(self, packet):

        if TCP in packet:
            return "TCP"
        elif UDP in packet:
            return "UDP"
        elif ICMP in packet:
            return "ICMP"
        elif ARP in packet:
            return "ARP"
        elif IPv6 in packet:
            return "IPv6"
        elif IP in packet:
            return "IP"

        return "OTHER"

    def process_packet(self, packet):

        current_time = time.monotonic()
        packet_size = len(packet)

        protocol = self.identify_protocol(packet)

        self.total_packets += 1
        self.total_bytes += packet_size
        self.protocols[protocol] += 1

        self.recent_packets.append(
            (current_time, packet_size)
        )

        self.remove_old_packets(current_time)

    def remove_old_packets(self, current_time):

        while self.recent_packets:
            packet_time, _ = self.recent_packets[0]

            if current_time - packet_time > 1:
                self.recent_packets.popleft()
            else:
                break

    def calculate_rates(self):

        current_time = time.monotonic()
        self.remove_old_packets(current_time)

        pps = len(self.recent_packets)

        bps = sum(
            size for _, size in self.recent_packets
        )

        self.peak_pps = max(self.peak_pps, pps)

        return pps, bps

    def show_live_statistics(self):

        pps, bps = self.calculate_rates()

        print("\n" + "-" * 50)
        print("         NETRIX LIVE TRAFFIC ANALYSIS")
        print("-" * 50)

        print(f"Total Packets       : {self.total_packets}")
        print(f"Total Bytes         : {self.total_bytes}")
        print(f"Current PPS         : {pps}")
        print(f"Current BPS         : {bps} bytes/sec")
        print(f"Peak PPS            : {self.peak_pps}")

        print("\nProtocol Distribution:")

        for protocol, count in self.protocols.most_common():
            print(f"{protocol:<10}: {count}")

        print("-" * 50)

    def show_final_report(self):

        print("\n" + "=" * 50)
        print("          NETRIX FINAL TRAFFIC REPORT")
        print("=" * 50)

        print(f"Total Packets : {self.total_packets}")
        print(f"Total Bytes   : {self.total_bytes}")
        print(f"Peak PPS      : {self.peak_pps}")

        print("\nProtocol Statistics:")

        for protocol, count in self.protocols.most_common():

            percentage = (
                count / self.total_packets * 100
                if self.total_packets else 0
            )

            print(
                f"{protocol:<10}: {count:<8} "
                f"{percentage:.2f}%"
            )

        print("=" * 50)
