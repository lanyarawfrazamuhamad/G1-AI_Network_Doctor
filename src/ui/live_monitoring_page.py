"""Privacy-conscious live metadata monitoring for the local machine."""
from __future__ import annotations

from datetime import datetime
from collections import Counter

from PySide6.QtCore import QObject, QThread, Signal, Slot
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QTableWidget, QTableWidgetItem, QFrame, QLineEdit
)


class CaptureWorker(QObject):
    packet_ready = Signal(str, str, str, str, str, str, str)
    status = Signal(str)
    finished = Signal()

    def __init__(self, interface: str):
        super().__init__()
        self.interface = interface
        self.sniffer = None

    @Slot()
    def start_capture(self):
        try:
            from scapy.all import AsyncSniffer
            self.sniffer = AsyncSniffer(
                iface=self.interface or None,
                prn=self._handle_packet,
                store=False,
            )
            self.sniffer.start()
            self.status.emit("Monitoring started — metadata only.")
        except Exception as exc:
            self.status.emit(f"Could not start capture: {exc}")
            self.finished.emit()

    def _handle_packet(self, packet):
        # Intentionally extract headers only; never read or save packet payload.
        try:
            from scapy.layers.inet import IP, TCP, UDP, ICMP
            from scapy.layers.inet6 import IPv6
            stamp = datetime.now().strftime("%H:%M:%S")
            source = destination = "-"
            sport = dport = "-"
            protocol = "OTHER"

            if packet.haslayer(IP):
                ip = packet[IP]
                source, destination = ip.src, ip.dst
            elif packet.haslayer(IPv6):
                ip = packet[IPv6]
                source, destination = ip.src, ip.dst

            if packet.haslayer(TCP):
                layer = packet[TCP]
                protocol = "TCP"
                sport, dport = str(layer.sport), str(layer.dport)
            elif packet.haslayer(UDP):
                layer = packet[UDP]
                protocol = "UDP"
                sport, dport = str(layer.sport), str(layer.dport)
            elif packet.haslayer(ICMP):
                protocol = "ICMP"
            elif packet.haslayer(IPv6):
                protocol = "IPv6"
            elif packet.haslayer(IP):
                protocol = "IP"

            self.packet_ready.emit(
                stamp, protocol, source, destination,
                sport, dport, str(len(packet))
            )
        except Exception:
            # Ignore malformed/unexpected packets without interrupting capture.
            return

    @Slot()
    def stop_capture(self):
        try:
            if self.sniffer and self.sniffer.running:
                self.sniffer.stop()
        except Exception as exc:
            self.status.emit(f"Capture stopped with a warning: {exc}")
        self.status.emit("Monitoring stopped.")
        self.finished.emit()


class LanDiscoveryWorker(QObject):
    device_found = Signal(str, str)
    status = Signal(str)
    finished = Signal()

    def __init__(self, subnet: str):
        super().__init__()
        self.subnet = subnet

    @Slot()
    def run(self):
        try:
            import ipaddress
            from scapy.all import ARP, Ether, srp
            network = ipaddress.ip_network(self.subnet, strict=False)
            if network.version != 4 or network.num_addresses > 256:
                raise ValueError("For safety, enter an IPv4 subnet with at most 256 addresses (for example 192.168.1.0/24).")
            packet = Ether(dst="ff:ff:ff:ff:ff:ff") / ARP(pdst=str(network))
            answered, _ = srp(packet, timeout=3, retry=1, verbose=False)
            for _, reply in answered:
                self.device_found.emit(str(reply.psrc), str(reply.hwsrc))
            self.status.emit(f"LAN discovery complete. Found {len(answered)} responding device(s).")
        except Exception as exc:
            self.status.emit(f"LAN discovery failed: {exc}. Check Npcap and permissions.")
        finally:
            self.finished.emit()


class LiveMonitoringPage(QWidget):
    context_updated = Signal(object)
    def __init__(self):
        super().__init__()
        self._thread = None
        self._worker = None
        self.counts = Counter()
        self.total_bytes = 0
        self.max_rows = 300

        root = QVBoxLayout(self)
        root.setSpacing(12)

        title = QLabel("LIVE NETWORK MONITORING")
        title.setObjectName("PageTitle")
        intro = QLabel(
            "Observe packet metadata visible to this computer. The monitor does not "
            "save packet contents, passwords, messages or file data."
        )
        intro.setObjectName("Muted")
        intro.setWordWrap(True)
        root.addWidget(title)
        root.addWidget(intro)

        notice = QLabel(
            "AUTHORIZED USE ONLY • This monitors the selected local network interface, "
            "not every device connected to your Wi-Fi."
        )
        notice.setObjectName("Warning")
        notice.setWordWrap(True)
        root.addWidget(notice)

        controls = QHBoxLayout()
        controls.addWidget(QLabel("Network interface:"))
        self.interface_box = QComboBox()
        self.interface_box.setMinimumWidth(260)
        self.refresh_button = QPushButton("Refresh")
        self.start_button = QPushButton("Start monitoring")
        self.stop_button = QPushButton("Stop")
        self.stop_button.setEnabled(False)
        controls.addWidget(self.interface_box, 1)
        controls.addWidget(self.refresh_button)
        controls.addWidget(self.start_button)
        controls.addWidget(self.stop_button)
        root.addLayout(controls)

        lan_controls = QHBoxLayout()
        lan_controls.addWidget(QLabel("LAN subnet (IPv4):"))
        self.subnet_input = QLineEdit()
        self.subnet_input.setPlaceholderText("Example: 192.168.1.0/24")
        self.subnet_input.setMaximumWidth(220)
        self.discover_button = QPushButton("Discover LAN devices")
        lan_controls.addWidget(self.subnet_input)
        lan_controls.addWidget(self.discover_button)
        lan_controls.addStretch()
        root.addLayout(lan_controls)

        self.device_table = QTableWidget(0, 2)
        self.device_table.setMaximumHeight(150)
        self.device_table.setHorizontalHeaderLabels(["LAN device IP", "MAC address"])
        self.device_table.horizontalHeader().setStretchLastSection(True)
        root.addWidget(self.device_table)

        metrics = QHBoxLayout()
        self.packet_label = self._metric("Packets", "0")
        self.bytes_label = self._metric("Observed bytes", "0")
        self.protocol_label = self._metric("Top protocol", "—")
        metrics.addWidget(self.packet_label)
        metrics.addWidget(self.bytes_label)
        metrics.addWidget(self.protocol_label)
        root.addLayout(metrics)

        self.status_label = QLabel("Ready. Select an interface and start monitoring.")
        self.status_label.setObjectName("Muted")
        root.addWidget(self.status_label)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Time", "Protocol", "Source IP", "Destination IP",
            "Source port", "Destination port", "Length"
        ])
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setMinimumHeight(300)
        root.addWidget(self.table, 1)

        self._discovery_thread = None
        self._discovery_worker = None
        self.refresh_button.clicked.connect(self.load_interfaces)
        self.discover_button.clicked.connect(self.discover_lan)
        self.start_button.clicked.connect(self.start_monitoring)
        self.stop_button.clicked.connect(self.stop_monitoring)
        self.load_interfaces()

    def _metric(self, name: str, value: str) -> QFrame:
        frame = QFrame()
        frame.setObjectName("Panel")
        layout = QVBoxLayout(frame)
        heading = QLabel(name.upper())
        heading.setObjectName("MetricTitle")
        number = QLabel(value)
        number.setObjectName("MetricValue")
        layout.addWidget(heading)
        layout.addWidget(number)
        frame.value_label = number
        return frame

    def load_interfaces(self):
        self.interface_box.clear()
        try:
            from scapy.all import get_if_list
            interfaces = get_if_list()
            self.interface_box.addItem("Default interface", "")
            for interface in interfaces:
                self.interface_box.addItem(interface, interface)
            self.status_label.setText(
                "Interfaces loaded. If capture fails on Windows, install Npcap "
                "and run the application with required permissions."
            )
        except Exception as exc:
            self.interface_box.addItem("Default interface", "")
            self.status_label.setText(f"Scapy interface list unavailable: {exc}")

    def discover_lan(self):
        if self._discovery_thread is not None:
            return
        subnet = self.subnet_input.text().strip()
        if not subnet:
            self.status_label.setText(
                "Enter your LAN IPv4 subnet, for example 192.168.1.0/24. "
                "Use the subnet assigned by your router."
            )
            return
        self.device_table.setRowCount(0)
        thread = QThread(self)
        worker = LanDiscoveryWorker(subnet)
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.device_found.connect(self.add_lan_device)
        worker.status.connect(self.status_label.setText)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(self._discovery_finished)
        thread.finished.connect(thread.deleteLater)
        self._discovery_thread, self._discovery_worker = thread, worker
        self.discover_button.setEnabled(False)
        thread.start()

    @Slot(str, str)
    def add_lan_device(self, ip, mac):
        row = self.device_table.rowCount()
        self.device_table.insertRow(row)
        self.device_table.setItem(row, 0, QTableWidgetItem(ip))
        self.device_table.setItem(row, 1, QTableWidgetItem(mac))
        self._emit_ai_context()

    @Slot()
    def _discovery_finished(self):
        self._discovery_thread = None
        self._discovery_worker = None
        self.discover_button.setEnabled(True)

    def start_monitoring(self):
        if self._thread is not None:
            return
        interface = self.interface_box.currentData() or ""
        self.table.setRowCount(0)
        self.counts.clear()
        self.total_bytes = 0
        self._update_metrics()

        thread = QThread(self)
        worker = CaptureWorker(interface)
        worker.moveToThread(thread)
        thread.started.connect(worker.start_capture)
        worker.packet_ready.connect(self.add_packet)
        worker.status.connect(self.status_label.setText)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(self._capture_finished)
        thread.finished.connect(thread.deleteLater)
        self._thread, self._worker = thread, worker
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.interface_box.setEnabled(False)
        self.refresh_button.setEnabled(False)
        thread.start()

    def stop_monitoring(self):
        if self._worker is not None:
            self._worker.stop_capture()

    @Slot(str, str, str, str, str, str, str)
    def add_packet(self, stamp, protocol, source, destination, sport, dport, length):
        row = self.table.rowCount()
        if row >= self.max_rows:
            self.table.removeRow(0)
            row -= 1
        self.table.insertRow(row)
        for col, value in enumerate((stamp, protocol, source, destination, sport, dport, length)):
            self.table.setItem(row, col, QTableWidgetItem(value))
        self.table.scrollToBottom()
        self.counts[protocol] += 1
        try:
            self.total_bytes += int(length)
        except ValueError:
            pass
        self._update_metrics()
        self._emit_ai_context()

    def _emit_ai_context(self):
        devices = []
        for row in range(self.device_table.rowCount()):
            ip_item = self.device_table.item(row, 0)
            mac_item = self.device_table.item(row, 1)
            devices.append({"ip": ip_item.text() if ip_item else "", "mac": mac_item.text() if mac_item else ""})
        self.context_updated.emit({
            "packets_seen": int(sum(self.counts.values())),
            "bytes_seen": int(self.total_bytes),
            "protocol_counts": dict(self.counts),
            "discovered_devices": devices,
            "capture_status": self.status_label.text(),
            "scope_note": "Metadata visible to this capture interface only; not all Wi-Fi traffic.",
        })

    def _update_metrics(self):
        self.packet_label.value_label.setText(f"{sum(self.counts.values()):,}")
        self.bytes_label.value_label.setText(f"{self.total_bytes:,}")
        self.protocol_label.value_label.setText(
            self.counts.most_common(1)[0][0] if self.counts else "—"
        )

    @Slot()
    def _capture_finished(self):
        self._thread = None
        self._worker = None
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.interface_box.setEnabled(True)
        self.refresh_button.setEnabled(True)
