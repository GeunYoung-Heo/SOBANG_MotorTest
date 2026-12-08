"""화면 구성 요소: 위쪽 연결 상태 줄, 관절 표, 오른쪽 관절 패널."""
import math

import numpy as np
from PySide6.QtCore import QTimer, Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QAbstractItemView, QButtonGroup, QCheckBox, QComboBox, QDialog, QDialogButtonBox,
                               QDoubleSpinBox, QFrame,
                               QGridLayout, QGroupBox, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox,
                               QSizePolicy, QSpinBox,
                               QFileDialog, QPushButton, QRadioButton, QScrollArea, QSplitter, QTableWidget,
                               QTableWidgetItem,
                               QTabWidget, QToolButton, QVBoxLayout, QWidget)
import pyqtgraph as pg

from . import protocol as P
from .config import TEAM_SPAN_DEG, TURN_TO_JOINT_DEG, driver_joint_gains
from .imu import AXIS_CHOICES, SENSOR_SHORT, axes_valid, gravity_body, roll_pitch_yaw
from .plots import JointPlots
from .stand_turn_tab import StandTurnTab
from .policy_walk import (FORWARD_DEFAULT, FORWARD_MAX, LEAN_OK_DEG, STATE_KO as STATE_KO_POLICY, TILT_LIMIT_DEG,
                          TRACK_LIMIT_DEG, TRACK_TIME_S, VBUS_STOP_V)
from .theme import C, dot_icon
from .walk import LOG_DIR, open_folder

CANABLE_VIDPID = (0x16D0, 0x117E)


def fmt_deg(q, digits=2):
    return "—" if q is None else f"{math.degrees(q):+.{digits}f}°"


def _vline():
    f = QFrame()
    f.setFrameShape(QFrame.VLine)
    f.setStyleSheet(f"color: {C['border']};")
    return f


def _label(text="", name=None, tip=None):
    lb = QLabel(text)
    if name:
        lb.setObjectName(name)
    if tip:
        lb.setToolTip(tip)
    return lb


def _scroll(w):
    """공간이 모자라면 버튼을 찌그러뜨리지 않고 스크롤."""
    sa = QScrollArea()
    sa.setWidget(w)
    sa.setWidgetResizable(True)
    sa.setFrameShape(QFrame.NoFrame)
    sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    return sa


def joint_state(app, name):
    """(색, 짧은 글) - 연결 표시와 표에서 같이 쓴다."""
    j = app.cfg.joint(name)
    ns = app.link.nodes[j.node]
    now = app.now()
    if not app.link.connected:
        return C["off"], "연결 안 됨"
    if not ns.online(now):
        return (C["critical"], "응답 끊김") if ns.ever_seen else (C["off"], "없음")
    if ns.axis_error:
        return C["critical"], "에러"
    if ns.state == P.STATE_CLOSED_LOOP:
        return C["real"], "위치 제어"
    if ns.state == P.STATE_IDLE:
        return C["good"], "힘 풀림"
    return C["warning"], P.state_text(ns.state)


# ====================================================================== 위쪽 연결 상태
class TopBar(QFrame):
    connect_requested = Signal(str, object, int)     # 어댑터 종류, 포트 목록(1~2개), 속도
    NONE2 = "(사용 안 함)"
    disconnect_requested = Signal()
    estop_requested = Signal()
    node_clicked = Signal(str)

    IFACES = [("slcan", "slcan (CANable 출고 펌웨어, COM)"), ("gs_usb", "gs_usb (candleLight)"),
              ("pcan", "pcan"), ("virtual", "가상 로봇 (장치 없이 연습)")]

    def __init__(self, app, virtual_buses=2):
        super().__init__()
        self.app = app
        self.virtual_buses = virtual_buses
        self.setObjectName("topbar")
        self.setStyleSheet(f"#topbar {{ background: {C['surface']}; border-bottom: 1px solid {C['border']}; }}")
        h = QHBoxLayout(self)
        h.setContentsMargins(10, 6, 10, 6)
        h.setSpacing(10)

        # 연결 상태
        box = QVBoxLayout()
        box.setSpacing(0)
        self.state_lbl = QLabel()
        f = self.state_lbl.font()
        f.setPointSizeF(12)
        f.setBold(True)
        self.state_lbl.setFont(f)
        self.state_detail = _label("", "muted")
        self.state_detail.setMaximumWidth(330)
        box.addWidget(self.state_lbl)
        box.addWidget(self.state_detail)
        h.addLayout(box)
        h.addWidget(_vline())

        # 어댑터 선택
        grid = QGridLayout()
        grid.setHorizontalSpacing(6)
        grid.setVerticalSpacing(3)
        self.iface = QComboBox()
        for key, text in self.IFACES:
            self.iface.addItem(text, key)
        self.channel = QComboBox()
        self.channel.setEditable(True)
        self.channel.setMinimumWidth(140)
        self.channel.setToolTip("포트 1: CANable 하나 (예: 왼다리 버스)")
        self.channel2 = QComboBox()
        self.channel2.setEditable(True)
        self.channel2.setMinimumWidth(140)
        self.channel2.setToolTip("포트 2: 두 번째 CANable (예: 오른다리 버스). 하나만 쓰면 '사용 안 함'.\n"
                                 "어느 노드가 어느 버스에 있는지는 연결하면 자동으로 알아냅니다.")
        self.refresh_btn = QToolButton()
        self.refresh_btn.setText("↻")
        self.refresh_btn.setToolTip("COM 포트 목록 다시 읽기")
        self.bitrate = QComboBox()
        for b in (500000, 250000, 1000000):
            self.bitrate.addItem(f"{b // 1000} kbps", b)
        self.connect_btn = QPushButton("연결")
        self.connect_btn.setObjectName("primary")
        self.connect_btn.setMinimumWidth(70)
        self.radxa_chk = QCheckBox("Radxa 경유")
        self.radxa_chk.setToolTip("켜면 CANable을 Radxa(로봇 온보드 PC)에 꽂고, 이 PC는 랜선으로 Radxa를 거쳐 통신합니다.\n"
                                  "연결할 때 SSH로 중계 프로그램(radxa/can_bridge.py)을 Radxa에 복사·실행합니다.\n"
                                  "Radxa의 CANable은 자동으로 찾습니다 (포트 칸은 쓰지 않음).")
        self.radxa_host = QLineEdit()
        self.radxa_host.setPlaceholderText("radxa")
        self.radxa_host.setMaximumWidth(120)
        self.radxa_host.setToolTip("SSH 별칭이나 주소 (기본 radxa = rock-3c.local). 이 PC에 SSH 키가 등록돼 있어야 합니다.\n"
                                   "이미 --listen으로 실행 중인 중계에 바로 붙으려면 tcp://IP:PORT")
        grid.addWidget(_label("CAN 어댑터", "muted"), 0, 0)
        grid.addWidget(self.iface, 0, 1, 1, 2)
        grid.addWidget(self.radxa_chk, 0, 3)
        grid.addWidget(self.radxa_host, 0, 4)
        grid.addWidget(_label("포트 1·2", "muted"), 1, 0)
        grid.addWidget(self.channel, 1, 1)
        grid.addWidget(self.channel2, 1, 2)
        grid.addWidget(self.refresh_btn, 1, 3)
        grid.addWidget(self.bitrate, 1, 4)
        grid.addWidget(self.connect_btn, 0, 5, 2, 1)
        h.addLayout(grid)
        h.addWidget(_vline())

        # 노드 표시
        ng = QGridLayout()
        ng.setHorizontalSpacing(3)
        ng.setVerticalSpacing(3)
        self.leds = {}
        left = [j for j in app.cfg.joints if "_left_" in j.name]
        right = [j for j in app.cfg.joints if "_right_" in j.name]
        for row, (side, js) in enumerate((("L", left), ("R", right))):
            ng.addWidget(_label(side, "muted"), row, 0)
            for col, j in enumerate(js):
                b = QToolButton()
                b.setText(str(j.node))
                b.setFixedSize(34, 22)
                b.clicked.connect(lambda _=False, n=j.name: self.node_clicked.emit(n))
                ng.addWidget(b, row, col + 1)
                self.leds[j.name] = b
        nbox = QVBoxLayout()
        nbox.setSpacing(1)
        legend = _label("노드  ● 힘 풀림  ● 위치 제어  ● 에러·끊김  ● 없음", "muted",
                        "초록: 연결됨·IDLE / 파랑: 위치 제어 / 빨강: 에러 또는 응답 끊김 / 회색: 한 번도 안 보임. "
                        "누르면 그 관절을 고릅니다.")
        legend.setText(f"노드  <span style='color:{C['good']}'>●</span> 힘 풀림  "
                       f"<span style='color:{C['real']}'>●</span> 위치 제어  "
                       f"<span style='color:{C['critical']}'>●</span> 에러·끊김  "
                       f"<span style='color:{C['off']}'>●</span> 없음")
        nbox.addWidget(legend)
        nbox.addLayout(ng)
        h.addLayout(nbox)
        h.addWidget(_vline())

        # 통계
        sbox = QVBoxLayout()
        sbox.setSpacing(0)
        self.vbus_lbl = _label("Vbus —", "value")
        self.stats_lbl = _label("", "muted")
        sbox.addWidget(self.vbus_lbl)
        sbox.addWidget(self.stats_lbl)
        h.addLayout(sbox)
        h.addStretch(1)

        self.estop = QPushButton("■ 모두 힘 풀기 (Esc)")
        self.estop.setObjectName("estop")
        self.estop.setToolTip("모든 노드에 IDLE 명령을 보내고 모든 목표를 지웁니다.\n"
                              "실제 비상 정지는 전원 차단 스위치로 하세요 (수업 Real Robot Safety).")
        h.addWidget(self.estop)

        self.iface.currentIndexChanged.connect(self._iface_changed)
        self.refresh_btn.clicked.connect(lambda: self.refresh_ports(keep=True))
        self.connect_btn.clicked.connect(self._connect_clicked)
        self.estop.clicked.connect(self.estop_requested.emit)
        self.radxa_chk.toggled.connect(self._radxa_toggled)

        cfg = app.cfg
        i = self.iface.findData(cfg.can_interface)
        self.iface.setCurrentIndex(max(0, i))
        bi = self.bitrate.findData(cfg.can_bitrate)
        self.bitrate.setCurrentIndex(max(0, bi))
        self.radxa_host.setText(cfg.radxa_host)
        self._iface_changed()
        self.radxa_chk.setChecked(cfg.radxa_enabled and cfg.can_interface != "virtual")

    def _radxa_toggled(self, on):
        if on:
            self.channel.clear()
            self.channel2.clear()
            self.channel.addItem("(Radxa에서 자동)", "")
            self.channel2.addItem("(Radxa에서 자동)", "")
        else:
            self._iface_changed()
        self.refresh()

    def _iface_changed(self):
        if self.radxa_chk.isChecked():
            return
        kind = self.iface.currentData()
        self.channel.clear()
        self.channel2.clear()
        self.channel.setEnabled(kind != "virtual")
        self.channel2.setEnabled(kind != "virtual")
        self.refresh_btn.setEnabled(kind == "slcan")
        self.bitrate.setEnabled(kind != "virtual")
        if kind == "slcan":
            self.refresh_ports(keep=False)
        elif kind == "gs_usb":
            self.channel.addItem("0", "0")
            self.channel2.addItem(self.NONE2, "")
            self.channel2.addItem("1", "1")
        elif kind == "pcan":
            self.channel.addItem("PCAN_USBBUS1", "PCAN_USBBUS1")
            self.channel2.addItem(self.NONE2, "")
            self.channel2.addItem("PCAN_USBBUS2", "PCAN_USBBUS2")
        else:
            two = self.virtual_buses == 2
            self.channel.addItem("(가상 버스 1)" if two else "(장치 없음)", "")
            self.channel2.addItem("(가상 버스 2)" if two else "(장치 없음)", "")

    def refresh_ports(self, keep=True):
        """COM 포트 목록을 다시 채운다.

        keep=True(↻ 버튼): 지금 고른 포트를 그대로 둔다 ('사용 안 함'도 유지).
        keep=False(처음·어댑터 바꿀 때): 저장된 포트, 없으면 CANable을 찾은 순서대로 포트 1·2에 넣는다.
        """
        cfg = self.app.cfg
        if keep:
            want1, want2 = self._channel_value(self.channel), self._channel_value(self.channel2)
        else:
            want1, want2 = cfg.can_channel, cfg.can_channel2
        auto = not keep and not cfg.can_channel
        self.channel.clear()
        self.channel2.clear()
        self.channel2.addItem(self.NONE2, "")
        try:
            from serial.tools import list_ports
            ports = sorted(list_ports.comports(), key=lambda p: p.device)
        except Exception:  # noqa: BLE001
            ports = []
        canables = []
        for p in ports:
            is_canable = (p.vid, p.pid) == CANABLE_VIDPID or "canable" in (p.description or "").lower()
            label = f"{p.device}  {'CANable' if is_canable else (p.description or '')}"
            self.channel.addItem(label, p.device)
            self.channel2.addItem(label, p.device)
            if is_canable:
                canables.append(p.device)
        if not ports:
            self.channel.addItem("(COM 포트 없음)", "")

        def pick(combo, dev):
            i = combo.findData(dev) if dev else -1
            if i >= 0:
                combo.setCurrentIndex(i)
            return i >= 0

        if not pick(self.channel, want1) and canables:
            pick(self.channel, canables[0])
        first = self._channel_value(self.channel)
        if auto:
            rest = [c for c in canables if c != first]
            if rest:
                pick(self.channel2, rest[0])
        elif want2 and want2 != first:
            pick(self.channel2, want2)

    def _channel_value(self, combo):
        data = combo.currentData()
        text = combo.currentText().strip()
        if data is not None and combo.itemText(combo.currentIndex()) == text:
            return data
        if not text or text == self.NONE2:
            return ""
        return text.split()[0]

    def _connect_clicked(self):
        if self.app.link.running:
            self.disconnect_requested.emit()
            return
        if self.radxa_chk.isChecked():
            host = self.radxa_host.text().strip() or "radxa"
            self.connect_requested.emit("radxa", [host], int(self.bitrate.currentData()))
            return
        ch1, ch2 = self._channel_value(self.channel), self._channel_value(self.channel2)
        chans = [ch1] + ([ch2] if ch2 else [])
        self.connect_requested.emit(self.iface.currentData(), chans, int(self.bitrate.currentData()))

    def refresh(self):
        app, link = self.app, self.app.link
        now = app.now()
        st = link.state
        col = {"connected": C["good"], "connecting": C["warning"], "error": C["critical"]}.get(st, C["muted"])
        text = {"connected": "연결됨", "connecting": "연결 중…", "error": "오류",
                "disconnected": "연결 안 됨"}[st]
        if st == "connected" and link.virtual is not None:
            text = "연결됨 (가상)"
        elif st == "connected" and link.radxa is not None:
            text = "연결됨 (Radxa 경유)"
        self.state_lbl.setText(f"<span style='color:{col}'>●</span> 실물 로봇 {text}")
        self.state_detail.setText(link.message if st != "connected" else link.descr)
        self.state_detail.setToolTip(link.message)
        running = link.running
        self.connect_btn.setText("끊기" if running else "연결")
        radxa = self.radxa_chk.isChecked()
        local = not running and not radxa
        virtual = self.iface.currentData() == "virtual"
        self.iface.setEnabled(local)
        self.refresh_btn.setEnabled(local and self.iface.currentData() == "slcan")
        self.bitrate.setEnabled(not running and (radxa or not virtual))
        self.channel.setEnabled(local and not virtual)
        self.channel2.setEnabled(local and not virtual)
        self.radxa_chk.setEnabled(not running and not virtual)
        self.radxa_host.setEnabled(not running and radxa)
        for name, b in self.leds.items():
            colr, short = joint_state(app, name)
            j = app.cfg.joint(name)
            ns = link.nodes[j.node]
            fg = "#ffffff" if colr not in (C["off"],) else C["muted"]
            b.setStyleSheet(f"QToolButton {{ background: {colr}; color: {fg}; border-radius: 4px; border: none;"
                            f" font-weight: bold; }}")
            err = P.decode_bits(ns.axis_error, P.AXIS_ERRORS)
            bi = link.bus_of(j.node)
            where = (f" · 버스 {bi + 1} ({link.channels[bi]})"
                     if link.n_buses > 1 and bi is not None and bi < len(link.channels) else "")
            tip = f"{j.short} · node {j.node} · {j.motor}{where}\n{short}"
            if ns.vbus is not None and ns.online(now):
                tip += f" · Vbus {ns.vbus:.2f} V"
            if err:
                tip += f"\naxis error: {err}"
            b.setToolTip(tip)
        vb = [ns.vbus for ns in link.nodes.values() if ns.vbus is not None and ns.online(now)]
        self.vbus_lbl.setText(f"Vbus {min(vb):.2f} V" + (f" ~ {max(vb):.2f}" if max(vb) - min(vb) > 0.2 else "")
                              if vb else "Vbus —")
        if st == "connected":
            s = link.stats
            lats = [ns.latency for ns in link.nodes.values() if ns.latency is not None and ns.online(now)]
            lat = f" · 응답 {1000 * sum(lats) / len(lats):.1f} ms" if lats else ""
            n_on = sum(ns.online(now) for ns in link.nodes.values())
            unk = f" · 설정 밖 node {sorted(link.unknown)}" if link.unknown else ""
            loads = s.get("loads") or [s["load"]]
            if len(loads) > 1:
                cnt = [sum(1 for n, b in link.node_bus.items() if b == i and n in link.nodes
                           and link.nodes[n].online(now)) for i in range(len(loads))]
                busl = " · ".join(f"버스{i + 1} {100 * x:.0f}% ({cnt[i]}개)" for i, x in enumerate(loads))
            else:
                busl = f"버스 약 {100 * loads[0]:.0f}%"
            rtt = s.get("rtt_ms")
            via = f" · Radxa 왕복 {rtt:.1f} ms" if rtt is not None else ""
            self.stats_lbl.setText(f"노드 {n_on}/{len(link.nodes)} · 폴링 {s['poll_hz']:.0f} Hz · "
                                   f"수신 {s['rx_fps']:.0f}/s · {busl}{lat}{via}"
                                   + (f" · 송신 실패 {s['tx_err']}" if s['tx_err'] else "") + unk)
        else:
            self.stats_lbl.setText("")


# ====================================================================== 관절 표
class JointTable(QTableWidget):
    joint_clicked = Signal(str)
    COLS = ["관절", "node", "상태", "실측", "목표", "시뮬", "실측−시뮬", "시뮬 범위", "실측 기록 범위", "영점",
            "방향", "Iq [A]", "알림"]

    def __init__(self, app):
        super().__init__(len(app.cfg.joints), len(self.COLS))
        self.app = app
        self.setHorizontalHeaderLabels(self.COLS)
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setAlternatingRowColors(True)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.horizontalHeader().setStretchLastSection(True)
        self._cache = {}
        self._sized = False
        self.verticalHeader().setDefaultSectionSize(22)
        tips = {6: "실측 각도 − 시뮬 각도. 같은 목표를 받았는데 크게 다르면 방향·영점·게인·마찰을 확인",
                8: "이번에 기록한 실측 최소~최대. 손으로 관절을 끝까지 돌려 보면 실물 범위와 시뮬 범위를 비교할 수 있음",
                9: "영점(zero_turn)이 있으면 '보정', 없으면 '미보정'(절대 각도 명령 불가)",
                10: "설정 파일의 방향. ✓ = 실물로 확인함 (보행 테스트는 12개 모두 ✓여야 시작)"}
        for c, t in tips.items():
            self.horizontalHeaderItem(c).setToolTip(t)
        self.rows = {}
        for r, j in enumerate(app.cfg.joints):
            self.rows[j.name] = r
            for c in range(len(self.COLS)):
                it = QTableWidgetItem("")
                if 3 <= c <= 11:
                    it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.setItem(r, c, it)
            self.item(r, 0).setText(j.short)
            self.item(r, 1).setText(str(j.node))
            info = app.infos.get(j.name)
            if info is None:
                self.item(r, 7).setText("모델에 없음")
            elif info.lo is not None:
                self.item(r, 7).setText(f"{math.degrees(info.lo):+.0f} ~ {math.degrees(info.hi):+.0f}°")
            else:
                self.item(r, 7).setText("제한 없음")
        self.itemSelectionChanged.connect(self._sel)
        self._block = False

    def _sel(self):
        if self._block:
            return
        rows = self.selectionModel().selectedRows()
        if rows:
            self.joint_clicked.emit(self.app.cfg.joints[rows[0].row()].name)

    def select(self, name):
        self._block = True
        self.selectRow(self.rows[name])
        self._block = False

    def _set(self, r, c, text, icon_color=None, tip=None):
        """바뀐 칸만 고친다 (setText마다 표 전체를 다시 재지 않게)."""
        key = (text, icon_color, tip)
        if self._cache.get((r, c)) == key:
            return
        self._cache[(r, c)] = key
        it = self.item(r, c)
        it.setText(text)
        if icon_color is not None:
            it.setIcon(dot_icon(icon_color))
        if tip is not None:
            it.setToolTip(tip)

    def refresh(self):
        app = self.app
        t = app.now()
        blank = C["surface"]
        for j in app.cfg.joints:
            r = self.rows[j.name]
            col, short = joint_state(app, j.name)
            self._set(r, 2, short, col)
            bi = app.link.bus_of(j.node)
            if app.link.n_buses > 1 and bi is not None:
                self._set(r, 1, f"{j.node} · 버스{bi + 1}", None, f"버스 {bi + 1} ({app.link.channels[bi]})"
                          if bi < len(app.link.channels) else None)
            else:
                self._set(r, 1, str(j.node))
            qr = app.real_q(j.name)
            qt = app.cmdr.target_q(j.name, t)
            qs = app.sim.q(j.name)
            self._set(r, 3, fmt_deg(qr, 1))
            self._set(r, 4, fmt_deg(qt, 1))
            self._set(r, 5, fmt_deg(qs, 1))
            notes = []
            if qr is not None and qs is not None:
                diff = math.degrees(qr - qs)
                # 영점이 없으면 실측 각도가 시뮬 기준이 아니므로 차이도 의미가 없다 → 경고하지 않음
                warn = j.calibrated and abs(diff) > 3.0
                tip = "3° 넘게 다름" if warn else ("" if j.calibrated else "영점이 없어 비교 의미 없음")
                self._set(r, 6, f"{diff:+.1f}°", C["warning"] if warn else (blank if j.calibrated else C["muted"]), tip)
                if warn:
                    notes.append(f"실물·시뮬 {diff:+.0f}° 차이")
            else:
                self._set(r, 6, "—", blank, "")
            lo, hi = app.range_rec[j.name]
            info = app.infos.get(j.name)
            if math.isfinite(lo):
                out = info is not None and info.lo is not None and j.calibrated and not (
                    info.in_range(lo, math.radians(2)) and info.in_range(hi, math.radians(2)))
                self._set(r, 8, f"{math.degrees(lo):+.1f} ~ {math.degrees(hi):+.1f}°",
                          C["serious"] if out else blank, "시뮬 관절 범위를 2° 넘게 벗어난 적 있음" if out else "")
                if out:
                    notes.append("시뮬 범위 밖 → 방향·영점 확인")
            else:
                self._set(r, 8, "—", blank, "")
            self._set(r, 9, "보정" if j.calibrated else "미보정", C["good"] if j.calibrated else C["uncal"])
            self._set(r, 10, f"{j.direction:+d}" + (" ✓" if j.dir_checked else ""))
            ns = app.link.nodes[j.node]
            on = ns.online(t)
            self._set(r, 11, "—" if ns.iq is None or not on else f"{ns.iq:+.2f}")
            if on and not j.calibrated:
                notes.insert(0, "영점 없음")
            if app.sweep_active and on and app.sweep_joint == j.name:
                sp = app.sweep_span(j.name) or 0.0
                if j.stop_lo_deg is None or j.stop_hi_deg is None:
                    notes.insert(0, f"가동범위 기록 중: 폭 {sp:.1f}°")
                else:
                    notes.insert(0, f"가동범위 기록 중: 폭 {sp:.1f}° / 모델 {j.stop_hi_deg - j.stop_lo_deg:.1f}°")
            if ns.axis_error and on:
                notes.insert(0, P.decode_bits(ns.axis_error, P.AXIS_ERRORS))
            if info is None:
                notes.append("MJCF에 관절 없음")
            self._set(r, 12, " · ".join(notes))
        if not self._sized:
            self.resizeColumnsToContents()
            for c, w in ((1, 74), (3, 62), (4, 62), (5, 62), (6, 80), (8, 120), (10, 64), (11, 60)):
                self.setColumnWidth(c, max(self.columnWidth(c), w))
            self._sized = True


CAL_HELP = """<b>영점·방향 확인 순서</b>
<ol>
<li>실물 로봇을 받침대에 매달고, 다리를 곧게 펴서 시뮬 0° 자세(오른쪽 화면의 처음 자세)와 같게 둡니다.</li>
<li>'모든 관절 지금 = 0°' (또는 관절마다 '지금 자세 = 0°' → '영점 정하기').</li>
<li>관절을 고르고 명령 탭에서 '토크 켜기' → '+5°'. 3D 화면의 노란 화살표가 회전축, 노란 호가 + 회전 방향입니다
(오른손 법칙: 엄지 = 화살표, 손가락이 감기는 쪽 = +).</li>
<li>실물이 왼쪽 그림과 같은 쪽으로 움직였으면 방향이 맞습니다. 반대로 움직였으면 '힘 풀기' → 방향 −1.
0° 자세에서 영점을 잡았다면 영점은 다시 잡지 않아도 됩니다.</li>
<li>힘을 푼 채 관절을 손으로 끝까지 돌려 관절 표의 '실측 기록 범위'를 '시뮬 범위'와 비교합니다.
기구 끝을 기준으로 영점을 잡으려면 '가동범위 기반 영점 세팅 시작' → 양쪽 끝까지 훑기 → '끝'을 씁니다.</li>
<li>'설정 저장'.</li>
</ol>
<p><b>전원 켤 때 기준 자세</b>: 코스 펌웨어는 전원을 켤 때 모터 1회전(관절 24°) 안의 위치만 압니다. 그래서 노드가
처음 보일 때 관절이 기준 자세 ±12° 안에 있다고 보고 24° 단위를 정합니다. 다른 자세에서 전원을 켰다면 관절을
기준 자세 근처로 옮기고 '각도 다시 맞추기'를 누르세요.</p>
<p><b>토크 부호(Iq)</b>: 드라이버 motor.config.direction (-1이면 Iq 부호가 실제 토크와 반대). BasicTest/data의
setup 백업에서 읽은 값이 기본입니다. 실물과 시뮬 토크 그래프의 부호가 반대면 바꿉니다.</p>
<p><b>보호 정지</b>: 토크가 켜진 관절의 목표-실측 차이나 전류가 정한 시간 넘게 크면 그 관절만 IDLE로 둡니다.
방향이 반대로 설정된 관절은 화면 각도로는 명령을 따르는 것처럼 보이다가 기구 끝에 막혀 큰 전류로 밀게 됩니다.</p>"""


SWEEP_HELP = """<b>가동범위 기반 영점 세팅</b> (관절 하나씩)
<ol>
<li>로봇을 매달고, 영점을 잡을 관절을 위 '관절 선택'에서 고릅니다. 그 관절의 힘을 풉니다 (다른 관절은 켜져 있어도 됩니다).
방향이 '실물로 확인함'이어야 합니다 (방향이 틀리면 폭은 맞아도 영점이 틀림).</li>
<li><b>가동범위 기반 영점 세팅 시작</b>을 누릅니다.</li>
<li>그 관절을 손으로 <b>양쪽 기구 끝까지</b> 천천히 돌리고, 끝에서 가볍게 한 번씩 댑니다 (세게 누르면 그만큼 넓게 나옵니다).
아래 줄에 '기록 폭 / 모델 폭'이 나오고, 폭이 충분하면 초록으로 바뀝니다. 빨리 돌리면 모터가 전압을 만드니 천천히.</li>
<li><b>끝 → 영점 계산·적용</b>을 누릅니다. 폭이 모델 폭과 −3°~+6° 안이면 영점이 바로 바뀝니다.
더 좁으면 바꾸지 않고(끝까지 못 감), 더 넓으면 한 번 더 묻습니다.</li>
<li><b>설정 저장</b>을 눌러야 파일(config/robot_config.json)에 남습니다.</li>
</ol>
<p><b>계산</b>: 엔코더 최소·최대가 양쪽 기구 끝이라고 보고, 두 끝에서 구한 영점의 평균을 씁니다. 실제 폭이 모델보다 넓으면
양쪽으로 넘어간 양이 상쇄됩니다 (남는 오차 = 두 끝에서 넘어간 양 차이의 절반).</p>
<p><b>기구 끝 각도</b>: MJCF 관절 한계입니다. 팀 레포의 auto_zero 실측(2026-12-04)에서 실제 폭이 MJCF보다 0.7~4.8° 넓었고,
hip pitch도 MJCF(165°)에 가까웠습니다 (메쉬 검사의 208.6°가 아님). 다르면 config/robot_config.json의 stop_lo_deg / stop_hi_deg를 고칩니다.</p>
<p><b>관절별 요령</b><br>
· hip roll: 다리를 옆으로 끝까지 벌리고(약 90°), 반대로 몸 안쪽 끝(약 10°)까지. 다리가 무거우니 받쳐서 천천히.<br>
· hip yaw: 발끝을 안쪽·바깥쪽 끝까지. 바깥쪽 끝은 다른 부품에 닿는 곳이라 같은 다리를 옆으로 조금 벌리면 잘 닿습니다
(팀은 hip roll 60° 벌린 상태). 안쪽은 반대쪽 다리에 먼저 닿지 않게 반대쪽 다리를 벌려 둡니다.<br>
· hip pitch: 다리를 앞으로 끝까지(약 109°), 뒤로 끝까지(약 56°). 무릎을 굽히면 앞으로 더 쉽게 갑니다.<br>
· knee: 완전히 펴고, 끝까지 굽힘 (140°).<br>
· ankle pitch: 발끝을 위·아래 끝까지 (90°). · ankle roll: 발바닥 안쪽·바깥쪽 끝까지 (30°).</p>"""

SWEEP_HINT = {
    "hip roll": "다리를 옆으로 끝까지(약 90°) 벌리고 몸 안쪽 끝(약 10°)까지. 다리를 받쳐서 천천히",
    "hip yaw": "발끝을 안쪽·바깥쪽 끝까지. 바깥쪽은 같은 다리를 옆으로 조금 벌리면 잘 닿고, 안쪽은 반대쪽 다리를 벌려 둠",
    "hip pitch": "다리를 앞으로 끝까지(약 109°), 뒤로 끝까지(약 56°). 무릎을 굽히면 앞으로 더 쉽게 감",
    "knee pitch": "무릎을 완전히 펴고 끝까지 굽힘 (140°)",
    "ankle pitch": "발끝을 위·아래 끝까지 (90°)",
    "ankle roll": "발바닥 안쪽·바깥쪽 끝까지 (30°)",
}


def sweep_hint(short):
    """'L hip roll' -> 그 관절 요령."""
    return SWEEP_HINT.get(short.split(" ", 1)[-1], "양쪽 기구 끝까지")


def sweep_text(r):
    """가동범위 기반 영점 결과를 사람이 읽는 글로."""
    b = r.get("basis")
    lines = [f"관절: {r['short']} (node {r['node']})"]
    if r["span"] is not None:
        span = f"기록 폭 {r['span']:.1f}°"
        if r["model_span"] is not None:
            span += f" / 모델 {r['model_span']:.1f}° ({r['span'] - r['model_span']:+.1f}°)"
        if r.get("team_span") is not None:
            span += f" · 팀 실측(12-04) {r['team_span']:.1f}°"
        lines.append(span)
    lines.append(f"판정: {r['msg']}")
    fmt = lambda x: "없음" if x is None else f"{x:+.2f}°"
    lines.append(f"기구 끝 (모델 한계): {fmt(r['stop_lo'])} ~ {fmt(r['stop_hi'])}")
    if b:
        how = {"avg": "양쪽 끝 평균", "lo": "하한 끝", "hi": "상한 끝"}[b]
        sh, q = r["shift"].get(b), r["q_now"].get(b)
        lines.append(f"영점 계산: {how}" + (f" → 각도 읽음이 {sh:+.2f}° 바뀜" if sh is not None else " (예전 영점 없음)"))
        if q is not None:
            lines.append(f"새 영점으로 본 지금 각도: {q:+.1f}°")
    return "\n".join(lines)


# ====================================================================== 오른쪽 관절 패널
class JointPanel(QWidget):
    joint_changed = Signal(str)
    message = Signal(str, bool)       # 글, 오류인지

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.name = app.cfg.joints[0].name
        v = QVBoxLayout(self)
        v.setContentsMargins(6, 6, 6, 6)
        v.setSpacing(6)

        # ---- 관절 선택
        top = QHBoxLayout()
        lab = QLabel("관절 선택")
        f = lab.font()
        f.setBold(True)
        f.setPointSizeF(10.5)
        lab.setFont(f)
        self.combo = QComboBox()
        for j in app.cfg.joints:
            self.combo.addItem(f"{j.short}   ·   node {j.node}   ·   {j.motor}", j.name)
        self.combo.setFont(f)
        self.prev_btn, self.next_btn = QToolButton(), QToolButton()
        self.prev_btn.setText("◀")
        self.next_btn.setText("▶")
        top.addWidget(lab)
        top.addWidget(self.combo, 1)
        top.addWidget(self.prev_btn)
        top.addWidget(self.next_btn)
        v.addLayout(top)

        # ---- 현재 상태
        gb = QGroupBox("현재 상태")
        g = QGridLayout(gb)
        g.setHorizontalSpacing(10)
        g.setVerticalSpacing(2)
        self.val = {}

        def add(row, col, key, title, tip=None):
            g.addWidget(_label(title, "muted", tip), row, col * 2)
            lb = _label("—", "value", tip)
            lb.setTextInteractionFlags(Qt.TextSelectableByMouse)
            g.addWidget(lb, row, col * 2 + 1)
            self.val[key] = lb

        add(0, 0, "state", "축 상태")
        add(0, 1, "err", "에러")
        add(1, 0, "real", "실측 각도", "엔코더 값을 영점·방향으로 바꾼 관절 각도 (시뮬 기준)")
        add(1, 1, "target", "목표")
        add(2, 0, "sim", "시뮬 각도")
        add(2, 1, "diff", "실측 − 시뮬")
        add(3, 0, "vel", "속도 실/시 °/s")
        add(3, 1, "tau", "토크 실/시 Nm", "실측 토크 = 방향 × 토크 부호 × Iq × kt × 15 (마찰 포함, 추정)")
        add(4, 0, "iq", "Iq 측정/명령 A")
        add(4, 1, "raw", "엔코더 원시", "드라이버 pos_estimate [motor turn]와 정수 turn 보정 k")
        add(5, 0, "range", "시뮬 범위")
        add(5, 1, "cal", "영점 · 방향")
        self.gains = _label("", "muted")
        self.gains.setWordWrap(True)
        g.addWidget(self.gains, 6, 0, 1, 4)
        g.setColumnStretch(1, 1)
        g.setColumnStretch(3, 1)
        split = QSplitter(Qt.Vertical)
        split.setChildrenCollapsible(False)
        v.addWidget(split, 1)
        split.addWidget(gb)

        # ---- 그래프
        pbox = QWidget()
        pv = QVBoxLayout(pbox)
        pv.setContentsMargins(0, 0, 0, 0)
        pv.setSpacing(2)
        pbar = QHBoxLayout()
        pbar.addWidget(_label("실시간 그래프", "muted"))
        pbar.addStretch(1)
        pbar.addWidget(_label("보기", "muted"))
        self.window_combo = QComboBox()
        for s in (5, 15, 30, 60):
            self.window_combo.addItem(f"{s} s", s)
        self.window_combo.setCurrentIndex(1)
        pbar.addWidget(self.window_combo)
        pv.addLayout(pbar)
        self.plots = JointPlots()
        self.plots.setMinimumHeight(200)
        pv.addWidget(self.plots, 1)
        split.addWidget(pbox)

        # ---- 명령 / 영점 탭
        self.tabs = QTabWidget()
        self.tabs.addTab(_scroll(self._build_cmd_tab()), "명령")
        self.tabs.addTab(_scroll(self._build_cal_tab()), "영점·방향 설정")
        self._policy_tab = self.tabs.addTab(_scroll(self._build_policy_tab()), "정책 보행")
        self.st_tab = StandTurnTab(app, lambda text, error: self._show(text, error), lambda fn, *a: self._do(fn, *a))
        self._st_tab = self.tabs.addTab(_scroll(self.st_tab), "서기·회전")
        self._imu_tab = self.tabs.addTab(_scroll(self._build_imu_tab()), "IMU 자세")
        self.tabs.setMinimumHeight(170)
        split.addWidget(self.tabs)
        split.setStretchFactor(0, 0)
        split.setStretchFactor(1, 1)
        split.setStretchFactor(2, 0)
        split.setSizes([215, 470, 265])
        self.msg = _label("", "msg_ok")
        self.msg.setWordWrap(True)
        self.msg.setMinimumHeight(18)
        v.addWidget(self.msg)
        self._msg_timer = QTimer(self)
        self._msg_timer.setSingleShot(True)
        self._msg_timer.timeout.connect(lambda: self.msg.setText(""))

        self.combo.currentIndexChanged.connect(lambda i: self._select(self.combo.itemData(i)))
        self.prev_btn.clicked.connect(lambda: self.combo.setCurrentIndex((self.combo.currentIndex() - 1)
                                                                         % self.combo.count()))
        self.next_btn.clicked.connect(lambda: self.combo.setCurrentIndex((self.combo.currentIndex() + 1)
                                                                         % self.combo.count()))
        self.window_combo.currentIndexChanged.connect(lambda _: self.plots.set_window(self.window_combo.currentData()))
        self._select(self.name)

    # ------------------------------------------------------------------ 명령 탭
    def _build_cmd_tab(self):
        w = QWidget()
        g = QGridLayout(w)
        g.setVerticalSpacing(6)
        app = self.app
        self.btn_on = QPushButton("토크 켜기")
        self.btn_on.setObjectName("primary")
        self.btn_on.setToolTip("CAN으로 위치 제어(closed loop) 진입. 지금 위치를 목표로 잡으므로 튀지 않습니다.")
        self.btn_off = QPushButton("힘 풀기")
        self.btn_clear = QPushButton("에러 지우기")
        self.send_real = QCheckBox("실물에 보내기")
        self.send_real.setChecked(True)
        self.send_real.setToolTip("끄면 명령이 시뮬에만 갑니다 (실물 연결 전 미리 보기).\n"
                                  "'힘 풀기'와 '모두 힘 풀기'는 이 설정과 상관없이 실물에 보냅니다.")
        row = QHBoxLayout()
        for b in (self.btn_on, self.btn_off, self.btn_clear):
            row.addWidget(b)
        row.addStretch(1)
        row.addWidget(self.send_real)
        g.addLayout(row, 0, 0, 1, 2)

        # 상대 이동
        # 모든 관절
        g.addWidget(_label("모든 관절", "muted", "연결된 12개 관절에 한 번에. 힘 풀기는 위쪽 빨간 '모두 힘 풀기' 또는 Esc"), 1, 0)
        allr = QHBoxLayout()
        self.btn_on_all = QPushButton("모든 관절 힘 주기")
        self.btn_on_all.setToolTip("연결된 모든 관절을 위치 제어로 켭니다. 관절마다 지금 위치를 목표로 잡으므로 튀지 않습니다\n"
                                   "(관절별 '토크 켜기'와 같음). 이미 켜진 관절은 그대로 둡니다.")
        self.btn_zero_all_move = QPushButton("모든 관절 0°로 이동")
        self.btn_zero_all_move.setToolTip("토크가 켜지고 영점이 있는 관절을 모두 0°로 옮깁니다. 같이 출발해서 같이 도착하고,\n"
                                          "가장 많이 움직이는 관절의 최고 속도가 아래 '속도'입니다. 범위 끝이 0°인 관절(무릎)은\n"
                                          "'범위 여유'만큼 안쪽(∓2°)까지 갑니다. '한 번 최대'를 넘는 관절이 있으면 거리를 보여 주고 묻습니다.\n"
                                          "('영점·방향 설정' 탭의 '모든 관절 지금 = 0°'는 영점을 정하는 것이고, 이것은 움직이는 것입니다.)")
        allr.addWidget(self.btn_on_all)
        allr.addWidget(self.btn_zero_all_move)
        allr.addWidget(_label("힘 풀기 = 위쪽 빨간 버튼 / Esc", "muted"))
        allr.addStretch(1)
        g.addLayout(allr, 1, 1)

        g.addWidget(_label("상대 이동", "muted"), 2, 0)
        rel = QHBoxLayout()
        rel.setSpacing(3)
        self.jog_btns = []
        for d in (-10, -5, -1):
            b = QPushButton(f"{d}°")
            b.clicked.connect(lambda _=False, d=d: self._do(app.move_rel, self.name, d))
            rel.addWidget(b)
            self.jog_btns.append(b)
        self.rel_spin = QDoubleSpinBox()
        self.rel_spin.setRange(-180, 180)
        self.rel_spin.setDecimals(1)
        self.rel_spin.setSingleStep(1.0)
        self.rel_spin.setValue(3.0)
        self.rel_spin.setSuffix(" °")
        self.rel_go = QPushButton("이동")
        rel.addSpacing(6)
        rel.addWidget(self.rel_spin)
        rel.addWidget(self.rel_go)
        rel.addSpacing(6)
        for d in (1, 5, 10):
            b = QPushButton(f"+{d}°")
            b.clicked.connect(lambda _=False, d=d: self._do(app.move_rel, self.name, d))
            rel.addWidget(b)
            self.jog_btns.append(b)
        g.addLayout(rel, 2, 1)

        # 절대 이동
        g.addWidget(_label("절대 이동", "muted"), 3, 0)
        ab = QHBoxLayout()
        self.abs_spin = QDoubleSpinBox()
        self.abs_spin.setRange(-180, 180)
        self.abs_spin.setDecimals(1)
        self.abs_spin.setSuffix(" °")
        self.abs_go = QPushButton("이 각도로")
        self.abs_zero = QPushButton("0°로")
        self.abs_now = QPushButton("지금 각도 넣기")
        self.abs_now.setToolTip("입력 칸에 지금 실측(없으면 시뮬) 각도를 넣습니다")
        ab.addWidget(self.abs_spin)
        ab.addWidget(self.abs_go)
        ab.addWidget(self.abs_zero)
        ab.addWidget(self.abs_now)
        ab.addStretch(1)
        g.addLayout(ab, 3, 1)

        # 속도·제한
        g.addWidget(_label("이동 설정", "muted"), 4, 0)
        st = QHBoxLayout()
        self.speed = QDoubleSpinBox()
        self.speed.setRange(1, 180)
        self.speed.setValue(app.cfg.max_speed_dps)
        self.speed.setSuffix(" °/s")
        self.speed.setToolTip("최소 저크 궤적의 최고 속도. 같은 궤적을 실물과 시뮬에 줍니다.")
        self.max_step = QDoubleSpinBox()
        self.max_step.setRange(1, 180)
        self.max_step.setValue(app.cfg.max_step_deg)
        self.max_step.setSuffix(" °")
        self.max_step.setToolTip("한 번 명령으로 움직일 수 있는 최대 각도")
        self.margin = QDoubleSpinBox()
        self.margin.setRange(0, 30)
        self.margin.setValue(app.cfg.limit_margin_deg)
        self.margin.setSuffix(" °")
        self.margin.setToolTip("영점이 있을 때 목표를 시뮬 관절 범위에서 이만큼 안쪽으로 자름")
        st.addWidget(_label("속도", "muted"))
        st.addWidget(self.speed)
        st.addWidget(_label("한 번 최대", "muted"))
        st.addWidget(self.max_step)
        st.addWidget(_label("범위 여유", "muted"))
        st.addWidget(self.margin)
        st.addStretch(1)
        g.addLayout(st, 4, 1)

        g.addWidget(_label("보호 정지", "muted",
                           "토크가 켜진 관절의 목표-실측 차이나 전류가 정한 시간 넘게 크면 그 관절만 IDLE로 둡니다.\n"
                           "방향이 반대로 설정되면 화면 각도는 명령을 따르는 것처럼 보이다가 기구 끝에 막혀\n"
                           "전류 한계(18 A)까지 밀 수 있어서 넣은 보호입니다."), 5, 0)
        gr = QHBoxLayout()
        self.guard_err = QDoubleSpinBox()
        self.guard_err.setRange(2, 90)
        self.guard_err.setValue(app.cfg.guard_err_deg)
        self.guard_err.setSuffix(" °")
        self.guard_cur = QDoubleSpinBox()
        self.guard_cur.setRange(1, 18)
        self.guard_cur.setDecimals(1)
        self.guard_cur.setValue(app.cfg.guard_current_a)
        self.guard_cur.setSuffix(" A")
        gr.addWidget(_label("목표-실측 오차", "muted"))
        gr.addWidget(self.guard_err)
        gr.addWidget(_label(f"{app.cfg.guard_err_s:g} s 넘게 · |Iq|", "muted"))
        gr.addWidget(self.guard_cur)
        gr.addWidget(_label(f"{app.cfg.guard_current_s:g} s 넘게", "muted"))
        gr.addStretch(1)
        g.addLayout(gr, 5, 1)
        self.guard_err.valueChanged.connect(lambda x: setattr(app.cfg, "guard_err_deg", x))
        self.guard_cur.valueChanged.connect(lambda x: setattr(app.cfg, "guard_current_a", x))

        self.btn_on.clicked.connect(lambda: self._do(app.enable, self.name))
        self.btn_on_all.clicked.connect(self._enable_all)
        self.btn_zero_all_move.clicked.connect(self._move_all_zero)
        self.btn_off.clicked.connect(lambda: self._do(app.disable, self.name))
        self.btn_clear.clicked.connect(lambda: self._do(app.clear_errors, self.name))
        self.rel_go.clicked.connect(lambda: self._do(app.move_rel, self.name, self.rel_spin.value()))
        self.abs_go.clicked.connect(lambda: self._do(app.move_abs, self.name, self.abs_spin.value()))
        self.abs_zero.clicked.connect(lambda: self._do(app.move_abs, self.name, 0.0))
        self.abs_now.clicked.connect(self._fill_abs_now)
        self.send_real.toggled.connect(lambda on: setattr(app, "send_real", on))
        self.speed.valueChanged.connect(lambda x: setattr(app.cfg, "max_speed_dps", x))
        self.max_step.valueChanged.connect(lambda x: setattr(app.cfg, "max_step_deg", x))
        self.margin.valueChanged.connect(lambda x: setattr(app.cfg, "limit_margin_deg", x))
        return w

    def _enable_all(self):
        done, already, skipped = self.app.enable_all()
        parts = []
        if done:
            parts.append(f"힘 줌 {len(done)}개")
        if already:
            parts.append(f"이미 켜짐 {len(already)}개")
        if skipped:
            parts.append(f"못 켬 {len(skipped)}개: " + "; ".join(f"{s} {r}" for s, r in skipped[:4])
                         + (" …" if len(skipped) > 4 else ""))
        self._show("모든 관절 힘 주기: " + (", ".join(parts) if parts else "켤 관절이 없습니다"),
                   bool(skipped) and not done)

    def _move_all_zero(self):
        app = self.app
        plan, skipped, T = app.plan_zero_all()
        if not plan:
            self._do(app.move_all_zero)
            return
        far = [p for p in plan if p["dist"] > app.cfg.max_step_deg + 1e-6]
        if far or skipped:
            rows = [f"· {p['short']}: {p['q_now']:+.1f}° → {p['q_to']:+.1f}° ({p['dist']:.1f}°)"
                    for p in sorted(plan, key=lambda p: -p["dist"])]
            text = (f"토크가 켜진 {len(plan)}개 관절을 0°로 옮깁니다. 같이 출발해서 {T:.1f}초 뒤에 같이 도착합니다 "
                    f"(가장 많이 움직이는 관절의 최고 속도 {app.cfg.max_speed_dps:g}°/s).\n\n" + "\n".join(rows))
            if far:
                text += (f"\n\n'한 번 최대'({app.cfg.max_step_deg:g}°)를 넘는 관절: "
                         + ", ".join(f"{p['short']} {p['dist']:.0f}°" for p in far)
                         + ". 그대로 움직입니다 (보호 정지는 켜져 있음).")
            if skipped:
                text += "\n\n움직이지 않는 관절: " + "; ".join(f"{s} ({r})" for s, r in skipped)
            text += "\n\n로봇 주변이 비어 있나요? 움직일까요?"
            if QMessageBox.question(self, "모든 관절 0°로 이동", text,
                                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
                self._show("모든 관절 0°로 이동: 취소", False)
                return
        if self._do(app.move_all_zero):
            return
        self._show(f"모든 관절 0°로 이동: {len(plan)}개, {T:.1f} s"
                   + (f" (건너뜀 {len(skipped)}개)" if skipped else ""), False)

    def _fill_abs_now(self):
        q = self.app.real_q(self.name)
        if q is None:
            q = self.app.sim.q(self.name)
        if q is not None:
            self.abs_spin.setValue(math.degrees(q))

    # ------------------------------------------------------------------ 영점 탭
    def _build_cal_tab(self):
        w = QWidget()
        g = QGridLayout(w)
        g.setVerticalSpacing(6)
        app = self.app

        g.addWidget(_label("영점 세트", "muted",
                           "어느 영점을 쓸지 고릅니다.\n"
                           "· 이 PC 영점: 이 GUI에서 잡은 영점 (config/robot_config.json의 zero_turn)\n"
                           "· 가동범위 기반 팀 영점: 팀 레포(promaaa/firefighter-robot)의 legs/calibration.json. auto_zero.py로 기구 끝에서 잰 값\n"
                           "바꿔도 '이 PC 영점'은 지워지지 않습니다. 토크가 켜진 관절이 있으면 바꿀 수 없습니다\n"
                           "(영점이 바뀌면 같은 목표에서 관절이 최대 4° 움직임). '설정 저장'을 누르면 다음에 켤 때도 이 세트를 씁니다."),
                    0, 0)
        zs = QHBoxLayout()
        self.zero_src = QComboBox()
        self.zero_src.addItem("이 PC 영점", "pc")
        self.zero_src.addItem("가동범위 기반 팀 영점", "team")
        self.zero_fetch_btn = QPushButton("팀 레포에서 가져오기")
        self.zero_fetch_btn.setToolTip("팀 레포 main의 legs/calibration.json을 git으로 받아 config/team_zero.json에 저장합니다\n"
                                       "(비공개 레포라 이 PC의 git 로그인이 필요. 수 초 걸림)")
        self.zero_file_btn = QPushButton("파일에서…")
        self.zero_file_btn.setToolTip("내 컴퓨터에 있는 팀 calibration.json 파일을 고릅니다 (git이 안 될 때)")
        self.zero_cmp_btn = QPushButton("차이 보기")
        self.zero_cmp_btn.setToolTip("관절마다 두 영점의 차이 (같은 자세에서 팀 영점으로 읽은 각도 − 이 PC 영점으로 읽은 각도)")
        for wdg in (self.zero_src, self.zero_fetch_btn, self.zero_file_btn, self.zero_cmp_btn):
            zs.addWidget(wdg)
        zs.addStretch(1)
        g.addLayout(zs, 0, 1)
        self.zero_src_status = _label("", "muted")
        self.zero_src_status.setWordWrap(True)
        self.zero_src_status.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        g.addWidget(self.zero_src_status, 1, 1)

        g.addWidget(_label("방향", "muted", "q = 방향 × (모터 위치 − 영점) / 15. 실물이 그림과 반대로 움직이면 바꿉니다."),
                    2, 0)
        d = QHBoxLayout()
        self.dir_grp = QButtonGroup(w)
        self.dir_p, self.dir_m = QRadioButton("+1"), QRadioButton("−1")
        self.dir_grp.addButton(self.dir_p, 1)
        self.dir_grp.addButton(self.dir_m, 2)   # Qt에서 id -1은 자동 번호라 2를 씀
        d.addWidget(self.dir_p)
        d.addWidget(self.dir_m)
        self.dir_chk = QCheckBox("실물로 확인함")
        self.dir_chk.setToolTip("토크 켜기 → +5°에서 실물이 시뮬(오른쪽 3D)과 같은 쪽으로 움직이는 것을 봤으면 체크.\n"
                                "설정 파일에 날짜로 남고, 정책 보행은 12개 모두 체크돼 있어야 시작합니다.\n"
                                "가동범위 기반 영점도 이 체크가 있어야 합니다.\n"
                                "방향을 바꾸면 체크가 지워집니다.")
        d.addWidget(self.dir_chk)
        d.addSpacing(16)
        d.addWidget(_label("토크 부호(Iq)", "muted",
                           "드라이버 motor.config.direction. -1인 보드는 Iq 부호가 실제 토크와 반대 "
                           "(BasicTest/bench/odrv_usb.torque_sign). 그래프의 실측 토크에만 쓰입니다."))
        self.ts_grp = QButtonGroup(w)
        self.ts_p, self.ts_m = QRadioButton("+1"), QRadioButton("−1")
        self.ts_grp.addButton(self.ts_p, 1)
        self.ts_grp.addButton(self.ts_m, 2)
        d.addWidget(self.ts_p)
        d.addWidget(self.ts_m)
        self.ts_src = _label("", "muted")
        d.addWidget(self.ts_src)
        d.addStretch(1)
        g.addLayout(d, 2, 1)

        g.addWidget(_label("영점", "muted"), 3, 0)
        z = QHBoxLayout()
        z.addWidget(_label("지금 자세 ="))
        self.zero_spin = QDoubleSpinBox()
        self.zero_spin.setRange(-180, 180)
        self.zero_spin.setDecimals(2)
        self.zero_spin.setSuffix(" °")
        z.addWidget(self.zero_spin)
        self.zero_btn = QPushButton("영점 정하기")
        self.zero_btn.setObjectName("primary")
        self.zero_btn.setToolTip("지금 실측 위치를 왼쪽 칸의 관절 각도로 정의합니다 (토크가 꺼져 있어야 함)")
        z.addWidget(self.zero_btn)
        z.addStretch(1)
        g.addLayout(z, 3, 1)
        g.addWidget(_label("빠른 값", "muted"), 4, 0)
        qz = QHBoxLayout()
        self.q0_btn = QPushButton("0°")
        self.qlo_btn = QPushButton("시뮬 하한")
        self.qhi_btn = QPushButton("시뮬 상한")
        for b in (self.q0_btn, self.qlo_btn, self.qhi_btn):
            b.setToolTip("칸에 값만 넣습니다. 관절을 그 자세로 둔 뒤 '영점 정하기'")
            qz.addWidget(b)
        qz.addStretch(1)
        g.addLayout(qz, 4, 1)

        g.addWidget(_label("전원 켤 때", "muted"), 5, 0)
        bz = QHBoxLayout()
        bz.addWidget(_label("기준 자세", tip="노드가 처음 보일 때 관절이 이 각도 ±12° 안에 있다고 보고 24° 주기 모호함을 풉니다"))
        self.boot_spin = QDoubleSpinBox()
        self.boot_spin.setRange(-180, 180)
        self.boot_spin.setDecimals(1)
        self.boot_spin.setSuffix(" °")
        bz.addWidget(self.boot_spin)
        self.rewrap_btn = QPushButton("각도 다시 맞추기")
        self.rewrap_btn.setToolTip("지금 관절이 기준 자세 ±12° 안에 있을 때 누르면 24° 단위 오차를 고칩니다")
        self.clear_zero_btn = QPushButton("영점 지우기")
        bz.addWidget(self.rewrap_btn)
        bz.addWidget(self.clear_zero_btn)
        bz.addStretch(1)
        g.addLayout(bz, 5, 1)

        g.addWidget(_label("가동범위로", "muted", "힘을 푼 채 관절을 양쪽 기구 끝까지 손으로 훑어 영점을 잡습니다"), 6, 0)
        sw = QHBoxLayout()
        self.sweep_start_btn = QPushButton("가동범위 기반 영점 세팅 시작")
        self.sweep_start_btn.setToolTip("선택한 관절의 엔코더 최소·최대 기록을 시작합니다 (그 관절의 힘이 풀려 있어야 함).\n"
                                        "그다음 그 관절을 손으로 양쪽 기구 끝까지 훑고 '끝 → 영점 계산·적용'.")
        self.sweep_end_btn = QPushButton("끝 → 영점 계산·적용")
        self.sweep_end_btn.setObjectName("primary")
        self.sweep_end_btn.setToolTip("기록을 멈추고, 양쪽 기구 끝(MJCF 한계)으로 영점을 계산합니다.\n"
                                      "폭이 모델과 −3°~+6° 안이면 바로 적용, 더 넓으면 한 번 더 묻고, 더 좁으면 바꾸지 않습니다.")
        self.sweep_cancel_btn = QPushButton("취소")
        sweep_help = QPushButton("?")
        sweep_help.setFixedWidth(30)
        sweep_help.setToolTip(SWEEP_HELP)
        sweep_help.clicked.connect(lambda: QMessageBox.information(self, "가동범위 기반 영점 세팅", SWEEP_HELP))
        for b in (self.sweep_start_btn, self.sweep_end_btn, self.sweep_cancel_btn, sweep_help):
            sw.addWidget(b)
        sw.addStretch(1)
        g.addLayout(sw, 6, 1)
        self.sweep_status = _label("", "muted")
        self.sweep_status.setWordWrap(True)
        self.sweep_status.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)   # 긴 글 때문에 탭이 넓어지지 않게
        g.addWidget(self.sweep_status, 7, 1)

        allrow = QHBoxLayout()
        self.zero_all_btn = QPushButton("모든 관절 지금 = 0°")
        self.zero_all_btn.setToolTip("연결된 모든 관절의 지금 자세를 0°로 정합니다 (다리 곧게, 발 평평)")
        self.rewrap_all_btn = QPushButton("모두 다시 맞추기")
        self.rewrap_all_btn.setToolTip("연결된 모든 관절이 기준 자세 ±12° 안에 있다고 보고 24° 단위를 다시 고릅니다")
        self.save_btn = QPushButton("설정 저장")
        self.save_btn.setObjectName("primary")
        more = QPushButton("확인 순서 ?")
        more.setToolTip(CAL_HELP)
        more.clicked.connect(lambda: QMessageBox.information(self, "영점·방향 확인 순서", CAL_HELP))
        self.dir_all_btn = QPushButton("방향 모두 확인함…")
        self.dir_all_btn.setToolTip("12개 관절 모두 +5° 시험으로 방향을 확인했을 때 한 번에 표시")
        allrow.addWidget(self.zero_all_btn)
        allrow.addWidget(self.rewrap_all_btn)
        allrow.addWidget(self.dir_all_btn)
        allrow.addWidget(more)
        allrow.addStretch(1)
        allrow.addWidget(self.save_btn)
        g.addLayout(allrow, 8, 0, 1, 2)
        g.setRowStretch(9, 1)
        self.sweep_start_btn.clicked.connect(self._sweep_start)
        self.zero_src.currentIndexChanged.connect(self._zero_src_changed)
        self.zero_fetch_btn.clicked.connect(self._zero_fetch)
        self.zero_file_btn.clicked.connect(self._zero_file)
        self.zero_cmp_btn.clicked.connect(self._zero_cmp)
        self.sweep_end_btn.clicked.connect(self._sweep_end)
        self.sweep_cancel_btn.clicked.connect(self._sweep_cancel)

        self.dir_grp.idClicked.connect(lambda i: self._do(app.set_direction, self.name, 1 if i == 1 else -1))
        self.dir_chk.toggled.connect(lambda on: self._do(app.set_dir_checked, self.name, on))
        self.dir_all_btn.clicked.connect(self._dir_all)
        self.ts_grp.idClicked.connect(lambda i: app.set_torque_sign(self.name, 1 if i == 1 else -1))
        self.zero_btn.clicked.connect(lambda: self._do(app.set_angle_here, self.name, self.zero_spin.value()))
        self.q0_btn.clicked.connect(lambda: self.zero_spin.setValue(0.0))
        self.qlo_btn.clicked.connect(lambda: self._set_zero_spin_limit(0))
        self.qhi_btn.clicked.connect(lambda: self._set_zero_spin_limit(1))
        self.boot_spin.valueChanged.connect(lambda x: app.set_boot_ref(self.name, x))
        self.rewrap_btn.clicked.connect(lambda: app.rewrap([self.name]))
        self.rewrap_all_btn.clicked.connect(lambda: app.rewrap())
        self.clear_zero_btn.clicked.connect(lambda: self._do(app.clear_zero, self.name))
        self.zero_all_btn.clicked.connect(self._zero_all)
        return w

    # ---- 영점 세트
    def _zero_rows_text(self):
        rows = self.app.zero_set_rows()
        lines = []
        for r in rows:
            d = "—" if r["diff"] is None else f"{r['diff']:+.2f}°"
            lines.append(f"{r['short']:<15s} {d}")
        return "\n".join(lines)

    def _zero_src_changed(self, _i):
        app = self.app
        src = self.zero_src.currentData()
        if src == app.cfg.zero_source:
            return
        if src == "team" and (app.cfg.team_zero or {}).get("joints"):
            text = (f"'{app.zero_source_label('team')}'으로 바꿉니다. 관절마다 각도 읽음이 아래만큼 바뀝니다\n"
                    "(같은 자세에서 팀 영점으로 읽은 각도 − 이 PC 영점으로 읽은 각도):\n\n" + self._zero_rows_text()
                    + "\n\n'이 PC 영점'은 지워지지 않아 언제든 되돌릴 수 있습니다. 팀 영점을 쓰는 동안에는 영점 편집이 잠깁니다."
                    "\n바꿀까요?")
            if QMessageBox.question(self, "영점 세트", text, QMessageBox.Yes | QMessageBox.No,
                                    QMessageBox.No) != QMessageBox.Yes:
                self._sync_zero_src()
                return
        err = app.set_zero_source(src)
        if err:
            self._show(err, True)
            self._sync_zero_src()
            return
        self._show(f"영점 세트: {app.zero_source_label()}. '설정 저장'을 누르면 다음에 켤 때도 이 세트를 씁니다", False)

    def _sync_zero_src(self):
        app = self.app
        self.zero_src.blockSignals(True)
        self.zero_src.setItemText(1, app.cfg.team_zero_label() if (app.cfg.team_zero or {}).get("joints")
                                  else "가동범위 기반 팀 영점 (아직 안 가져옴)")
        self.zero_src.setCurrentIndex(max(0, self.zero_src.findData(app.cfg.zero_source)))
        self.zero_src.blockSignals(False)

    def _zero_fetch(self):
        if self._do(self.app.start_fetch_team_zero):
            return
        self._show("팀 레포에서 legs/calibration.json을 받는 중…", False)

    def _zero_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "팀 calibration.json 고르기", "", "JSON (*.json)")
        if not path:
            return
        err, note = self.app.import_team_zero_file(path)
        self._show(err or note, bool(err))
        self._sync_zero_src()

    def _zero_cmp(self):
        app = self.app
        if not (app.cfg.team_zero or {}).get("joints"):
            self._show("팀 영점을 아직 가져오지 않았습니다 ('팀 레포에서 가져오기')", True)
            return
        tz = app.cfg.team_zero
        head = (f"지금 쓰는 세트: {app.zero_source_label()}\n"
                f"팀 영점: {tz.get('source', '')} {tz.get('path', '')} · 커밋 {tz.get('file_commit') or '-'} "
                f"({tz.get('file_date') or '-'}) · 가져온 때 {tz.get('imported_at', '-')}\n\n"
                "관절마다 '팀 영점으로 읽은 각도 − 이 PC 영점으로 읽은 각도' (같은 자세):\n\n")
        QMessageBox.information(self, "영점 비교", head + self._zero_rows_text())

    def _refresh_zero_src(self):
        app = self.app
        tf = app.team_fetch
        if tf and tf.get("state") in ("done", "error"):
            self._show(tf["msg"], tf["state"] == "error")
            app.team_fetch = None
        self._sync_zero_src()
        has_team = bool((app.cfg.team_zero or {}).get("joints"))
        busy = app.walk.active or app.policy.active or app.sweep_active
        self.zero_src.setEnabled(not busy)
        self.zero_fetch_btn.setEnabled(not (tf and tf.get("state") == "running"))
        self.zero_cmp_btn.setEnabled(has_team)
        rows = [r for r in app.zero_set_rows() if r["diff"] is not None]
        big = max(rows, key=lambda r: abs(r["diff"]), default=None)
        diff = (f" · 두 영점 차이 최대 {abs(big['diff']):.1f}° ({big['short']})" if big else "")
        if tf and tf.get("state") == "running":
            txt = f"<span style='color:{C['warning']}'>팀 레포에서 받는 중…</span>"
        elif app.cfg.zero_source == "team":
            txt = (f"<span style='color:{C['real']}'><b>지금: {app.zero_source_label()}</b></span>{diff} · "
                   "영점 편집 잠김 (이 PC 영점으로 바꾸면 풀림)")
        elif has_team:
            txt = f"지금: <b>이 PC 영점</b>{diff}"
        else:
            txt = "지금: <b>이 PC 영점</b> · 팀 영점은 아직 가져오지 않았습니다 ('팀 레포에서 가져오기')"
        self.zero_src_status.setText(txt)

    def _set_zero_spin_limit(self, which):
        info = self.app.infos.get(self.name)
        if info is None or info.lo is None:
            self._show("시뮬 모델에 이 관절의 범위가 없습니다", True)
            return
        self.zero_spin.setValue(math.degrees(info.lo if which == 0 else info.hi))
        self._show("관절을 그 끝까지 손으로 돌려 둔 상태에서 '영점 정하기'를 누르세요", False)

    def _dir_all(self):
        missing = [j.short for j in self.app.cfg.joints if not j.dir_checked]
        if not missing:
            self._show("12개 관절 모두 이미 '실물로 확인함'입니다", False)
            return
        r = QMessageBox.question(
            self, "방향 모두 확인함",
            "아래 관절 모두, 토크를 켜고 +5°를 줬을 때 실물이 시뮬(오른쪽 3D)과\n"
            "같은 쪽으로 움직이는 것을 확인했습니까?\n\n" + ", ".join(missing) +
            "\n\n'예'를 누르면 '실물로 확인함'으로 표시합니다. 정책 보행은 12개 모두 표시돼 있어야 시작합니다.\n"
            "('설정 저장'을 눌러야 파일에 남습니다)")
        if r != QMessageBox.Yes:
            return
        n = self.app.check_all_dirs()
        self._show(f"방향 확인함 표시 {n}개. '설정 저장'을 눌러야 파일에 남습니다", False)

    def _zero_all(self):
        r = QMessageBox.question(self, "모든 관절 영점",
                                 "연결된 모든 관절의 지금 자세를 0°로 정합니다.\n"
                                 "로봇이 시뮬 0° 자세(다리 곧게, 발 평평)에 있나요?")
        if r != QMessageBox.Yes:
            return
        done, skipped = self.app.zero_all_here()
        self._show(f"영점 설정 {len(done)}개" + (f", 건너뜀 {len(skipped)}개 (연결 없음 또는 토크 켜짐)"
                                              if skipped else ""), False)

    def _sweep_start(self):
        if self._do(self.app.sweep_start, self.name):
            return
        j = self.app.cfg.joint(self.name)
        self._show(f"{j.short} 기록 중: 손으로 양쪽 기구 끝까지 천천히 훑은 뒤 '끝 → 영점 계산·적용' "
                   f"({sweep_hint(j.short)})", False)

    def _sweep_end(self):
        r = self.app.sweep_finish()
        if r is None:
            return
        title = "가동범위 기반 영점"
        if r["applied"]:
            self._show(f"{r['short']} 영점 적용 ({r['msg']}). '설정 저장'을 눌러야 파일에 남습니다", False)
            QMessageBox.information(self, title, sweep_text(r) + "\n\n영점을 적용했습니다. '설정 저장'을 눌러야 파일에 남습니다.")
            return
        if r["status"] in ("wide", "one") and r["cands"]:
            ans = QMessageBox.question(self, title, sweep_text(r) + "\n\n그래도 이 영점을 적용할까요?",
                                       QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if ans == QMessageBox.Yes:
                err = self.app.sweep_apply_anyway(r)
                if err:
                    self._show(err, True)
                else:
                    self._show(f"{r['short']} 영점 적용 (확인 후). '설정 저장'을 눌러야 파일에 남습니다", False)
                return
            self._show(f"{r['short']}: 영점을 바꾸지 않았습니다", False)
            return
        QMessageBox.warning(self, title, sweep_text(r) + "\n\n영점을 바꾸지 않았습니다.")
        self._show(f"{r['short']}: 영점을 바꾸지 않았습니다 ({r['msg']})", True)

    def _sweep_cancel(self):
        self.app.sweep_cancel()
        self._show("가동범위 기록 취소 (영점 그대로)", False)

    def _refresh_sweep(self, connected, use_real):
        app = self.app
        active = app.sweep_active
        if active and not connected:
            app.sweep_cancel()
            active = False
            self._show("연결이 끊겨 가동범위 기록을 취소했습니다", True)
        self.sweep_start_btn.setEnabled(connected and not active)
        self.sweep_end_btn.setEnabled(active)
        self.sweep_cancel_btn.setEnabled(active)
        j = app.cfg.joint(self.name)
        if active and use_real and app.sweep_joint == self.name:
            self.btn_on.setEnabled(False)
        if active:
            pg = app.sweep_progress()
            self.sweep_start_btn.setText(f"기록 중: {pg['short']}")
            sp, ms = pg["span"], pg["model_span"]
            txt = f"<span style='color:{C['warning']}'>● {pg['short']} 기록 중 {pg['elapsed']:.0f} s</span>"
            if sp is None:
                txt += " · 아직 기록 없음 (관절을 움직이세요)"
            elif ms is None:
                txt += f" · 기록 폭 {sp:.1f}°"
            else:
                diff = sp - ms
                ok = -app.SWEEP_NARROW_DEG <= diff <= app.SWEEP_WIDE_DEG
                col = C["good"] if ok else (C["warning"] if diff < 0 else C["serious"])
                txt += (f" · 기록 폭 <span style='color:{col}'><b>{sp:.1f}°</b></span> / 모델 {ms:.1f}° ({diff:+.1f}°)"
                        + (" ✓ 끝까지 갔으면 '끝'" if ok else (" (양쪽 끝까지 더)" if diff < 0 else " (모델보다 넓음)")))
            if pg["q_range"] is not None and pg["stop_lo"] is not None and pg["stop_hi"] is not None:
                txt += (f"<br>지금 영점으로 본 기록 범위 {pg['q_range'][0]:+.1f}° ~ {pg['q_range'][1]:+.1f}° "
                        f"(모델 {pg['stop_lo']:+.1f}° ~ {pg['stop_hi']:+.1f}°)")
            if pg["name"] != self.name:
                txt += f"<br>지금 고른 관절({j.short})이 아니라 {pg['short']}를 기록 중입니다"
            self.sweep_status.setText(txt)
        else:
            self.sweep_start_btn.setText(f"가동범위 기반 영점 세팅 시작 ({j.short})")
            lo, hi = j.stop_lo_deg, j.stop_hi_deg
            if not connected:
                self.sweep_status.setText("실물 로봇에 연결하면 쓸 수 있습니다")
            elif lo is None or hi is None:
                self.sweep_status.setText(f"{j.short}: 기구 끝 각도가 " + ("없습니다" if lo is None and hi is None else
                                                                       "한쪽만 있습니다 (폭으로 확인할 수 없음)"))
            else:
                team = TEAM_SPAN_DEG.get(j.name)
                self.sweep_status.setText(
                    f"{j.short}: 힘 푼 채 '시작' → 손으로 양쪽 기구 끝까지 → '끝'. 모델 폭 {hi - lo:.1f}° "
                    f"({lo:+.1f}° ~ {hi:+.1f}°)" + (f", 팀 실측 {team:.1f}°" if team is not None else "")
                    + f" · {sweep_hint(j.short)}")

    # ------------------------------------------------------------------ 정책 보행 탭
    def _build_policy_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setSpacing(6)
        prow = QHBoxLayout()
        prow.setSpacing(6)
        prow.addWidget(_label("정책", None, "Radxa에서 돌릴 정책 (radxa/policies/<이름>/, 연결할 때 Radxa에 복사됨).\n"
                                           "RL 절차서 2026-11-25: real_clamp12부터. 버스 전압이 21.5 V 아래로 떨어지거나 "
                                           "SMPS가 흔들리면 9 → 6."))
        self.pw_policy = QComboBox()
        for p in self.app.policy.policies:
            self.pw_policy.addItem(p["label"], p["name"])
            self.pw_policy.setItemData(self.pw_policy.count() - 1, p["tip"], Qt.ToolTipRole)
        i = self.pw_policy.findData(self.app.policy.policy_name)
        if i >= 0:
            self.pw_policy.setCurrentIndex(i)
        prow.addWidget(self.pw_policy, 1)
        v.addLayout(prow)
        self.pw_policy_note = _label("", "muted")
        self.pw_policy_note.setWordWrap(True)
        v.addWidget(self.pw_policy_note)
        row = QHBoxLayout()
        self.pw_start = QPushButton("▶ 보행 시작 (서기 자세로)")
        self.pw_start.setObjectName("primary")
        self.pw_start.setToolTip("Radxa에서 정책 보행 루프를 시작합니다: 지금 자세에서 서기 자세까지 4초 동안 옮기고 유지합니다.\n"
                                 "정책은 아직 켜지지 않습니다 (발이 바닥에 닿은 뒤 '정책 켜기').")
        self.pw_floor = QPushButton("정책 켜기 (발 닿은 뒤)")
        self.pw_floor.setToolTip("서기 자세를 유지하는 중에, 발이 바닥에 닿은 뒤 누릅니다. 직전 행동 0으로 정책을 시작하고\n"
                                 "아래 '앞으로 걷는 속도'로 바로 걷습니다. 공중에서 켜면 정책이 다리를 휘두릅니다 (RL 절차서 S3).")
        self.pw_stand = QPushButton("◼ 제자리에 서기")
        self.pw_stand.setToolTip("걷는 중에 누르면 정책을 끄고 1초 동안 서기 자세로 돌아가 드라이버 PD로 버팁니다 (힘은 풀지 않음).\n"
                                 "다시 걸으려면 '정책 켜기'. 정책 없이 PD만으로 서 있으면 넘어질 수 있으니 하네스는 그대로 둡니다\n"
                                 "(RL 절차서: 시뮬에서도 5초 안에 약 17 %가 넘어짐). 서 있는 동안에도 기울기 30° 정지는 켜져 있습니다.\n"
                                 "정책을 켠 채 멈추게 하려면 아래 '제자리 0' (속도 0, 정책이 균형을 잡으며 제자리걸음할 수 있음).")
        self.pw_stop = QPushButton("■ 멈춤 · 힘 풀기")
        self.pw_stop.setObjectName("estop")
        self.pw_stop.setToolTip("정책을 바로 끝내고 모든 관절 IDLE (Esc와 같음)")
        self.pw_open = QPushButton("기록 폴더")
        for b in (self.pw_start, self.pw_floor, self.pw_stand, self.pw_stop):
            row.addWidget(b)
        row.addStretch(1)
        row.addWidget(self.pw_open)
        v.addLayout(row)
        self.pw_status = _label("", None)
        self.pw_status.setWordWrap(True)
        self.pw_status.setTextInteractionFlags(Qt.TextSelectableByMouse)
        v.addWidget(self.pw_status)

        sp = QHBoxLayout()
        sp.setSpacing(6)
        sp.addWidget(_label("앞으로 걷는 속도", None, "앞으로만 걷습니다 (옆걸음·회전 0). 0~0.5 m/s (학습 범위). "
                                                     "정책을 켜는 순간부터 이 속도로 걷고, 걷는 중에 바꾸면 바로 Radxa로 갑니다."))
        self.pw_vx = QDoubleSpinBox()
        self.pw_vx.setRange(0.0, FORWARD_MAX)
        self.pw_vx.setSingleStep(0.05)
        self.pw_vx.setDecimals(2)
        self.pw_vx.setSuffix(" m/s")
        self.pw_vx.setKeyboardTracking(False)
        self.pw_vx.setValue(FORWARD_DEFAULT)
        sp.addWidget(self.pw_vx)
        self.pw_quick = []
        for vx, text in ((0.0, "제자리 0"), (0.1, "0.1"), (0.2, "0.2"), (0.3, "0.3")):
            b = QPushButton(text)
            b.setToolTip("정책을 켠 채 속도 0 (정책이 균형을 잡음, 제자리걸음할 수 있음). 정책을 끄고 서기 자세로 버티려면 "
                         "'제자리에 서기'" if vx == 0.0 else f"앞으로 {vx:.1f} m/s")
            b.clicked.connect(lambda _=False, x=vx: self._pw_set(x))
            sp.addWidget(b)
            self.pw_quick.append(b)
        sp.addStretch(1)
        v.addLayout(sp)
        self.pw_torque = QCheckBox("토크 한계 6 N·m (Radxa가 목표를 잘라서)")
        self.pw_torque.setChecked(True)
        v.addWidget(self.pw_torque)
        note = _label(f"Esc 또는 '모두 힘 풀기' = 즉시 정책 끝 + 모든 관절 힘 풀기. 자동 정지 (RL 절차서 11-25): "
                      f"몸통 기울기 {TILT_LIMIT_DEG:g}° 초과(정책 중), 관절 추종 오차 {TRACK_LIMIT_DEG:g}°가 "
                      f"{TRACK_TIME_S:g}초 이어짐(보낸 목표 − 엔코더), 버스 전압 {VBUS_STOP_V:g} V 미만(GUI), "
                      "드라이버 오류·응답 끊김, IMU 끊김, 주기가 10 ms 넘게 5번 연속 늦음. "
                      f"기울기 {TILT_LIMIT_DEG:g}°를 넘으면 하네스가 받치도록 줄 길이를 맞춥니다. 시험 중 로봇을 밀거나 "
                      "당기지 마세요 (새 정책은 밀기에 약함). 처음 2초 동안 몸통이 계속 앞으로 숙으면 바로 Esc. "
                      "기록: logs/policy_walk_날짜_시각_정책_한계/ (Radxa의 real_walk.npz를 끝날 때 가져옴).", "muted")
        note.setWordWrap(True)
        v.addWidget(note)
        v.addStretch(1)

        self.pw_start.clicked.connect(self._pw_start)
        self.pw_floor.clicked.connect(self._pw_floor)
        self.pw_stand.clicked.connect(lambda: self._do(self.app.policy.stand))
        self.pw_stop.clicked.connect(lambda: self.app.idle_all("정책 보행 '멈춤' 버튼"))
        self.pw_open.clicked.connect(lambda: open_folder(self.app.policy.log_dir or LOG_DIR))
        self.pw_vx.valueChanged.connect(lambda _=0.0: self._pw_cmd())
        self.pw_torque.toggled.connect(self._pw_torque_toggled)
        self.pw_policy.currentIndexChanged.connect(self._pw_policy_changed)
        self._pw_sync_policy()
        return w

    def _pw_policy_changed(self, _i):
        pw = self.app.policy
        name = self.pw_policy.currentData()
        err = pw.select_policy(name)
        if err:
            self._show(err, True)
            i = self.pw_policy.findData(pw.policy_name)
            self.pw_policy.blockSignals(True)
            self.pw_policy.setCurrentIndex(max(0, i))
            self.pw_policy.blockSignals(False)
        self._pw_sync_policy()

    def _pw_torque_toggled(self, on):
        pw = self.app.policy
        if not pw.trained_clamp:            # real_walk만 체크박스로 켜고 끔
            pw.torque_clamp = bool(on)

    def _pw_sync_policy(self):
        """고른 정책에 맞춰 토크 한계 체크박스와 설명 줄을 바꾼다."""
        pw = self.app.policy
        info = pw.policy_info() or {}
        self.pw_policy.setToolTip(info.get("tip", ""))
        self.pw_torque.blockSignals(True)
        if pw.trained_clamp:
            self.pw_torque.setText(f"토크 한계 {pw.limit_nm:g} N·m (정책이 학습한 Radxa 목표 자르기, 항상 켬)")
            self.pw_torque.setChecked(True)
            self.pw_torque.setToolTip(
                f"{pw.policy_name}은 Radxa 목표 자르기를 넣고 학습했습니다 (policy.yaml torque_clamp_nm = {pw.limit_nm:g}).\n"
                "Radxa가 20 ms마다 목표를 보내기 직전에 드라이버 PD 토크 Kp·(목표 − 각도) − Kd·속도가 "
                f"±{pw.limit_nm:g} N·m 안에 들도록 목표를 자릅니다.\n"
                "그 사이 20 ms는 드라이버가 자기 전류 한계(18 A: 무릎·고관절 약 18 N·m, 발목 약 23 N·m)까지 PD를 돌립니다.\n"
                "학습 조건이라 끌 수 없습니다. 드라이버 설정은 바꾸지 않습니다 (전류 한계 18 A, torque_lim 없음).")
        else:
            self.pw_torque.setText("토크 한계 6 N·m (Radxa가 목표를 잘라서)")
            self.pw_torque.setChecked(bool(pw.torque_clamp))
            self.pw_torque.setToolTip(
                "real_walk는 관절 토크 6 N·m 한계로 학습했습니다. 이 드라이버 펌웨어(ODrive 0.5.1)는 CAN으로 전류 한계를 바꾸지\n"
                "못해서, Radxa가 20 ms마다 목표를 보내기 직전에 드라이버 PD 토크 Kp·(목표 − 각도) − Kd·속도가 ±6 N·m 안에\n"
                "들도록 목표를 자릅니다. 다음 목표까지 20 ms 사이에 관절이 밀리면 잠깐 넘을 수 있습니다 (근사).\n"
                "끄면 드라이버 한계 18 A까지 나옵니다 (무릎·고관절 약 18 N·m, 발목 약 23 N·m, 12 A SMPS 과부하 위험).\n"
                "시작할 때의 값으로 정해지고, 정책 보행 중에는 바꿀 수 없습니다.")
        self.pw_torque.blockSignals(False)
        self.pw_torque.setEnabled(not pw.active and not pw.trained_clamp)    # 화면 갱신을 기다리지 않고 바로 잠금
        tip = info.get("tip", "").replace("\n", " ")
        extra = (" 정책을 켜면 고관절·무릎이 몇 도(정책마다 2–15°) 펴집니다 (서기 자세보다 덜 굽힌 자세를 고름, 정상)."
                 if pw.trained_clamp else "")
        self.pw_policy_note.setText(tip + extra)

    def _pw_floor(self):
        pw = self.app.policy
        warn = pw.floor_check()
        if warn and QMessageBox.question(
                self, "정책 켜기", warn + ".\n\n그래도 정책을 켤까요?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        self._do(pw.floor)

    def _pw_set(self, vx):
        self.pw_vx.blockSignals(True)
        self.pw_vx.setValue(vx)
        self.pw_vx.blockSignals(False)
        self._pw_cmd()

    def _pw_cmd(self):
        err = self.app.policy.set_forward(self.pw_vx.value())
        if err:
            self._show(err, True)

    def _pw_start(self):
        pw = self.app.policy
        probs = pw.preflight()
        if probs:
            self._show("정책 보행을 시작할 수 없습니다: " + " / ".join(probs), True)
            return
        notes = pw.notes()
        self._pw_cmd()
        text = (f"Radxa에서 정책 보행을 시작합니다.\n\n"
                f"· 정책: {pw.policy_name}\n"
                f"· 영점: {self.app.zero_source_label()}\n"
                "· 지금 자세에서 서기 자세(무릎 22.9°)까지 4초 동안 움직이고 유지합니다.\n"
                "· 정책은 '정책 켜기'를 눌러야 켜집니다 (발이 바닥에 닿은 뒤, 하네스를 느슨하게).\n"
                f"· 정책을 켜면 앞으로 {pw.command[0]:.2f} m/s로 걷습니다 (옆걸음·회전 없음).\n"
                + (f"· 토크 한계 {pw.limit_nm:g} N·m (정책이 학습한 Radxa 목표 자르기)\n"
                   "· 정책을 켜면 고관절·무릎이 몇 도(2–15°) 펴집니다 (정상)\n" if pw.trained_clamp else
                   f"· 토크 한계 6 N·m: {'켬 (Radxa가 목표를 잘라서)' if pw.clamp_on else '끔 (드라이버 18 A까지)'}\n")
                + f"· 자동 정지: 기울기 {TILT_LIMIT_DEG:g}°, 추종 오차 {TRACK_LIMIT_DEG:g}°·{TRACK_TIME_S:g}초, "
                  f"버스 전압 {VBUS_STOP_V:g} V 미만\n"
                "· Esc = 즉시 멈춤 + 모두 힘 풀기\n\n"
                f"로봇이 하네스에 걸려 있고 ({TILT_LIMIT_DEG:g}° 넘게 기울면 하네스가 받치는 길이), "
                "전원 차단 스위치 담당이 준비됐나요?")
        if notes:
            text += "\n\n주의:\n· " + "\n· ".join(notes)
        if QMessageBox.question(self, "정책 보행 시작", text) != QMessageBox.Yes:
            return
        err = pw.start()
        if err:
            self._show(err, True)
        else:
            self._show("정책 보행 시작: 서기 자세로 이동 중", False)

    def _refresh_policy(self):
        pw = self.app.policy
        if self.pw_policy.currentData() != pw.policy_name:     # '서기·회전' 탭이 real_clamp12로 바꿨을 수 있음
            i = self.pw_policy.findData(pw.policy_name)
            if i >= 0:
                self.pw_policy.blockSignals(True)
                self.pw_policy.setCurrentIndex(i)
                self.pw_policy.blockSignals(False)
                self._pw_sync_policy()
        other = pw.kind == "standturn"                       # '서기·회전' 탭의 실행 (상태는 그 탭에서)
        st = "idle" if other and pw.state in ("stopped", "error") else pw.state
        active = pw.active
        self.pw_start.setEnabled(not active)
        self.pw_floor.setEnabled(st == "hold" and not other)
        self.pw_stand.setEnabled(st == "walk" and not other)
        self.pw_stop.setEnabled(active)
        self.pw_torque.setEnabled(not active and not pw.trained_clamp)
        self.pw_policy.setEnabled(not active)
        for b in self.pw_quick + [self.pw_vx]:
            b.setEnabled(not (active and other))
        if active and other:
            self.pw_status.setText(f"<span style='color:{C['warning']}'>'서기·회전' 탭에서 실행 중입니다 "
                                   f"({pw.policy_name} + {pw.turn_name}). 상태와 명령은 그 탭에서 봅니다.</span> "
                                   f"<span style='color:{C['serious']}'><b>비상: Esc</b></span>")
            return
        col = {"walk": C["real"], "hold": C["good"], "ramp": C["warning"], "starting": C["warning"], "stand": C["warning"],
               "stopped": C["muted"], "error": C["critical"]}.get(st, C["muted"])
        s = pw.status
        head = f"<span style='color:{col}'>●</span> <b>{STATE_KO_POLICY.get(st, st)}</b>"
        if st == "ramp":
            head += f" {100 * float(s.get('ramp', 0.0)):.0f}%"
        lines = [head]
        if active:
            lines[0] += f"  <span style='color:{C['serious']}'><b>비상: Esc</b> = 즉시 멈춤 + 모두 힘 풀기</span>"
        if active:
            name = pw.started.get("policy") or pw.policy_name
            lim = pw.started.get("limit_nm", pw.limit_nm)
            on = pw.started.get("torque_clamp", pw.clamp_on)
            lines.append(f"정책 <b>{name}</b> · 토크 한계 {f'{lim:g} N·m' if on else '끔 (18 A)'}")
        if st == "hold":
            ln = pw.lean()
            lean = ("IMU 자세 없음" if ln is None else
                    f"IMU 앞 숙임 <span style='color:{C['good'] if abs(ln[0]) <= LEAN_OK_DEG else C['warning']}'>"
                    f"<b>{ln[0]:+.1f}°</b></span> (기준 {LEAN_OK_DEG:g}° 안) · 오른쪽 {ln[1]:+.1f}°")
            lines.append(f"<b>발이 바닥에 닿으면 하네스를 느슨하게 하고 '정책 켜기'</b> → 앞으로 {pw.command[0]:.2f} m/s로 "
                         f"걷기 · {lean}")
        if active and s:
            t_walk = f" · 정책 {self.app.now() - pw.floor_t:.1f} s" if st == "walk" and pw.floor_t else ""
            lim_s = s.get("limit_nm")
            lim_txt = f"{lim_s:g} N·m" if isinstance(lim_s, (int, float)) else "토크"
            vb = pw.vbus_min
            lines.append(f"주기 {s.get('period_ms', 0):.1f} ms · 엔코더 읽기 {s.get('read_ms', 0):.1f} ms · "
                         f"IMU {s.get('imu_age_ms', 0):.0f} ms 전 · 기울기 {s.get('tilt', 0):.1f}° / {TILT_LIMIT_DEG:g}°"
                         + (f" · {lim_txt} 한계: 잘림 {s.get('clamped_joints', 0)}개 (누적 {100 * float(s.get('clamp_frac') or 0):.0f}% 주기)"
                            if s.get("torque_clamp") else f" · <span style='color:{C['warning']}'>토크 한계 꺼짐 (18 A)</span>")
                         + t_walk
                         + (f" · <span style='color:{C['warning']}'>엔코더 놓침 {s['miss']}</span>"
                            if s.get("miss") else ""))
            te = s.get("track_err_deg")
            lines.append((f"추종 오차 지금 {te:.0f}° (최대 {s.get('track_err_max_deg', 0):.0f}°, 정지 {TRACK_LIMIT_DEG:g}°·"
                          f"{TRACK_TIME_S:g} s)" if isinstance(te, (int, float)) else "추종 오차: Radxa가 알리지 않음 (옛 중계)")
                         + " · 버스 전압 최저 "
                         + (f"<span style='color:{C['good'] if vb[1] >= VBUS_STOP_V + 1.0 else C['warning']}'>"
                            f"{vb[1]:.1f} V</span> (정지 {VBUS_STOP_V:g} V)" if vb else "읽는 중"))
            c = s.get("command") or [0, 0, 0]
            lines.append(f"Radxa가 쓰는 속도: 앞으로 {c[0]:.2f} m/s"
                         + (f" <span style='color:{C['warning']}'>(옆 {c[1]:+.2f}, 회전 {c[2]:+.2f})</span>"
                            if c[1] or c[2] else ""))
        if st in ("stopped", "error") and pw.reason:
            lines.append(f"<span style='color:{C['critical'] if st == 'error' else C['ink2']}'>"
                         f"{'멈춘 이유' if st == 'stopped' else '이유'}: {pw.reason}</span>")
        if pw.fetch_note and not other:
            lines.append(f"<span style='color:{C['muted']}'>{pw.fetch_note}</span>")
        if not active:
            probs = pw.preflight()
            notes = pw.notes()
            if probs:
                lines.append(f"<span style='color:{C['warning']}'>⚠ " + "<br>⚠ ".join(probs) + "</span>")
            else:
                lines.append(f"시작 준비 완료: Radxa 경유, 12개 관절, IMU 확인 · 정책 {pw.policy_name} "
                             f"(토크 한계 {f'{pw.limit_nm:g} N·m' if pw.clamp_on else '끔'})")
            if notes:
                lines.append(f"<span style='color:{C['muted']}'>※ " + "<br>※ ".join(notes) + "</span>")
        self.pw_status.setText("<br>".join(lines))

    # ------------------------------------------------------------------ IMU 자세 탭
    def _build_imu_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setSpacing(6)
        g = QGridLayout()
        g.setHorizontalSpacing(8)
        g.setVerticalSpacing(4)
        sensor = _label("BMI088 (Grove 6-Axis) · I2C, 헤더 핀 1·3·5·6 · Radxa가 자세 계산 (Mahony)", None,
                        "가속도·자이로만 내는 센서라 Radxa가 학습 레포의 bmi088.py(Mahony 필터)로 자세를 계산합니다.\n"
                        "Radxa 경유로 연결하면 자동으로 시작합니다.")
        self.imu_bus = QSpinBox()
        self.imu_bus.setRange(0, 9)
        self.imu_bus.setPrefix("/dev/i2c-")
        self.imu_bus.setToolTip("BMI088이 꽂힌 I2C 버스 (2026-11-23 확인: /dev/i2c-3, 가속도 0x19, 자이로 0x69)")
        self.imu_axes = []
        for _ in range(3):
            c = QComboBox()
            for a in AXIS_CHOICES:
                c.addItem(a, a)
            self.imu_axes.append(c)
        self.imu_axes_ok = _label("", "muted")
        g.addWidget(_label("센서", "muted"), 0, 0)
        g.addWidget(sensor, 0, 1, 1, 4)
        g.addWidget(_label("I2C 버스", "muted"), 1, 0)
        g.addWidget(self.imu_bus, 1, 1)
        g.addWidget(_label("축", "muted", "몸통 x(앞), y(왼쪽), z(위) 방향에 놓인 IMU 축 (보드에 찍힌 X, Y, Z).\n"
                           "2026-11-23 실물 확인: +y, −x, +z (보드가 몸통 대비 z축으로 90° 돌아가 있음)"), 2, 0)
        axes_row = QHBoxLayout()
        axes_row.setSpacing(4)
        for c, nm in zip(self.imu_axes, ("몸통 앞(x) =", "왼쪽(y) =", "위(z) =")):
            c.setFixedWidth(64)
            axes_row.addWidget(_label(nm, "muted"))
            axes_row.addWidget(c)
            axes_row.addSpacing(6)
        axes_row.addWidget(self.imu_axes_ok)
        axes_row.addStretch(1)
        g.addLayout(axes_row, 2, 1, 1, 4)
        v.addLayout(g)

        row = QHBoxLayout()
        self.imu_apply_btn = QPushButton("적용 · 다시 시작")
        self.imu_apply_btn.setObjectName("primary")
        self.imu_apply_btn.setToolTip("이 설정으로 Radxa의 IMU 프로그램을 다시 시작합니다. BMI088은 처음 2 s 동안 로봇을 "
                                      "똑바로·가만히 두세요 (자이로 바이어스·수평).\n설정 파일에는 '설정 저장'(Ctrl+S) 때 들어갑니다.")
        self.imu_stop_btn = QPushButton("끄기")
        row.addWidget(self.imu_apply_btn)
        row.addWidget(self.imu_stop_btn)
        row.addStretch(1)
        v.addLayout(row)
        self.imu_status = _label("", None)
        self.imu_status.setWordWrap(True)
        self.imu_status.setTextInteractionFlags(Qt.TextSelectableByMouse)
        v.addWidget(self.imu_status)

        gv = QGridLayout()
        gv.setHorizontalSpacing(10)
        gv.setVerticalSpacing(2)
        self.imu_val = {}
        for i, (key, title, tip) in enumerate((
                ("rp", "roll · pitch", "roll +: 오른쪽이 내려감, pitch +: 앞으로 숙임 (Z-Y-X 오일러각)"),
                ("g", "중력 (몸통)", "정책 관측 6–8과 같은 값. 똑바로 서면 (0, 0, −1)"),
                ("w", "자이로 °/s", "몸통 좌표 각속도 (BMI088은 시작 때 잰 바이어스를 뺀 값)"),
                ("a", "|가속도|", "가만히 있으면 1.000 g (BMI088 환산 확인용). IM10A는 출력 설정에 따라 없음"),
                ("yaw", "yaw (참고)", "지자기 없이는 시간이 지나며 틀어집니다. 그림에는 반영하지 않습니다"))):
            gv.addWidget(_label(title, "muted", tip), i, 0)
            lb = _label("—", "value", tip)
            lb.setTextInteractionFlags(Qt.TextSelectableByMouse)
            gv.addWidget(lb, i, 1)
            self.imu_val[key] = lb
        gv.setColumnStretch(1, 1)
        v.addLayout(gv)

        self.imu_plot = pg.PlotWidget()
        self.imu_plot.setMinimumHeight(130)
        self.imu_plot.setMaximumHeight(170)
        p = self.imu_plot.getPlotItem()
        p.showGrid(x=True, y=True, alpha=0.12)
        p.setMouseEnabled(x=False, y=False)
        p.setMenuEnabled(False)
        p.hideButtons()
        p.setXRange(-20, 0, padding=0)
        p.setLabel("left", "°", color=C["ink2"])
        p.setLabel("bottom", "시간 [s]  (0 = 지금)", color=C["ink2"])
        for ax in ("left", "bottom"):
            p.getAxis(ax).setPen(pg.mkPen(C["axis"]))
            p.getAxis(ax).setTextPen(pg.mkPen(C["muted"]))
        p.addLegend(offset=(6, 4))
        self.imu_curves = (p.plot(pen=pg.mkPen(C["real"], width=2), name="roll"),
                           p.plot(pen=pg.mkPen(C["target"], width=2), name="pitch"))
        v.addWidget(self.imu_plot)

        guide = _label("<b>축 점검</b> (로봇을 똑바로 세운 채 적용, BMI088은 2 s 가만히):<br>"
                       "1. 똑바로: 중력 ≈ (0, 0, −1), roll·pitch ≈ 0°<br>"
                       "2. 앞으로 숙임: pitch +, 중력 x > 0, 숙이는 동안 자이로 y > 0<br>"
                       "3. 오른쪽으로 기울임: roll +, 중력 y < 0, 기울이는 동안 자이로 x > 0<br>"
                       "4. 왼쪽으로 돎: 자이로 z > 0<br>"
                       "틀리면 축을 바꾸고 적용합니다. 3D 위 <b>자세 반영 (IMU)</b>을 켜면 왼쪽 그림이 실물과 같은 쪽으로 "
                       "기울어야 합니다.", "muted")
        guide.setWordWrap(True)
        v.addWidget(guide)
        v.addStretch(1)

        self._imu_load_widgets()
        for c in self.imu_axes:
            c.currentIndexChanged.connect(lambda _: self._imu_axes_check())
        self.imu_apply_btn.clicked.connect(self._imu_apply)
        self.imu_stop_btn.clicked.connect(self._imu_stop)
        return w

    def _imu_load_widgets(self):
        cfg = self.app.cfg
        self.imu_bus.setValue(cfg.imu_i2c_bus)
        for c, a in zip(self.imu_axes, cfg.imu_axes):
            c.setCurrentIndex(max(0, c.findData(a)))
        self._imu_axes_check()

    def _imu_axes_check(self):
        axes = [c.currentData() for c in self.imu_axes]
        ok = axes_valid(axes)
        self.imu_axes_ok.setText("" if ok else "오른손 좌표가 아님")
        self.imu_axes_ok.setStyleSheet("" if ok else f"color: {C['critical']};")
        return ok

    def _imu_apply(self):
        app = self.app
        cfg = app.cfg
        if not self._imu_axes_check():
            self._show("IMU 축 설정이 오른손 좌표가 아닙니다 (한 축이 겹치거나 부호 하나를 바꿔야 함)", True)
            return
        cfg.imu_sensor = "bmi088"
        cfg.imu_i2c_bus = int(self.imu_bus.value())
        cfg.imu_axes = [c.currentData() for c in self.imu_axes]
        err = app.imu_apply()
        if err:
            if app.link.connected:
                self._show(err, True)
            else:
                self._show("IMU 설정을 바꿨습니다. Radxa 경유로 연결하면 이 설정으로 시작합니다", False)
        else:
            self._show("IMU 다시 시작: 2 s 동안 로봇을 가만히", False)

    def _imu_stop(self):
        self.app.link.imu_stop()
        self._show("IMU 끔", False)

    def _refresh_imu(self):
        app = self.app
        s = app.link.imu.snapshot()
        st = s["state"]
        col = {"ok": C["good"], "calibrating": C["warning"], "starting": C["warning"], "stale": C["serious"],
               "error": C["critical"]}.get(st, C["muted"])
        ko = {"off": "꺼짐", "starting": "시작 중", "calibrating": "보정 중 — 로봇을 똑바로·가만히",
              "ok": "받는 중", "stale": "값이 끊김", "error": "오류"}.get(st, st)
        name = SENSOR_SHORT.get(s["sensor"], s["sensor"])
        head = f"<span style='color:{col}'>●</span> <b>{ko}</b>" + (f" · {name}" if name else "")
        if st in ("ok", "stale") and s["age"] is not None:
            head += f" · {s['hz']:.0f} Hz · {1000 * s['age']:.0f} ms 전"
        lines = [head]
        if s["detail"]:
            lines.append(f"<span style='color:{C['muted']}'>{s['detail']}</span>")
        if s["text"]:
            lines.append(f"<span style='color:{col}'>{s['text']}</span>")
        link = app.link
        if st == "off" and not link.connected:
            lines.append(f"<span style='color:{C['muted']}'>Radxa 경유로 연결하면 자동으로 시작하고 3D '자세 반영'도 "
                         "켜집니다 (가상 로봇은 가짜 IMU). CANable이 없어도 연결됩니다.</span>")
        elif link.connected and link.radxa is None and link.virtual is None:
            lines.append(f"<span style='color:{C['muted']}'>지금은 노트북에 CANable을 바로 꽂은 연결이라 IMU를 읽지 "
                         "않습니다. IMU는 Radxa에 꽂고 'Radxa 경유'로 연결하세요.</span>")
        self.imu_status.setText("<br>".join(lines))
        self.imu_stop_btn.setEnabled(st not in ("off",))
        q = s["q"]
        if q is None:
            for lb in self.imu_val.values():
                lb.setText("—")
            return
        r, p, y = (math.degrees(x) for x in roll_pitch_yaw(q))
        gb = gravity_body(q)
        self.imu_val["rp"].setText(f"{r:+.2f}° · {p:+.2f}°")
        self.imu_val["g"].setText(f"{gb[0]:+.3f}  {gb[1]:+.3f}  {gb[2]:+.3f}")
        wv = s["w"]
        self.imu_val["w"].setText("—" if wv is None else "  ".join(f"{math.degrees(c):+7.2f}" for c in wv))
        av = s["a"]
        self.imu_val["a"].setText("—" if av is None else f"{float(np.linalg.norm(av)) / 9.80665:.3f} g")
        self.imu_val["yaw"].setText(f"{y:+.1f}°")

    def refresh_imu_plot(self):
        if self.tabs.currentIndex() != self._imu_tab:
            return
        t, r, p = self.app.link.imu.series(20.0)
        self.imu_curves[0].setData(t, r)
        self.imu_curves[1].setData(t, p)

    # ------------------------------------------------------------------ 공통
    def _do(self, fn, *args):
        err = fn(*args)
        if err:
            self._show(err, True)
        return err

    def _show(self, text, error):
        self.msg.setObjectName("msg_err" if error else "msg_ok")
        self.msg.setStyleSheet(f"color: {C['serious'] if error else C['ink2']};")
        self.msg.setText(("⚠ " if error else "") + text)
        self._msg_timer.start(8000)
        self.message.emit(text, error)

    def select(self, name):
        i = self.combo.findData(name)
        if i >= 0 and i != self.combo.currentIndex():
            self.combo.setCurrentIndex(i)

    def _select(self, name):
        self.name = name
        app = self.app
        j = app.cfg.joint(name)
        info = app.infos.get(name)
        app.link.selected_node = j.node
        if info is not None and info.lo is not None:
            self.plots.set_limits(math.degrees(info.lo), math.degrees(info.hi))
        else:
            self.plots.set_limits(None, None)
        kp_d, kd_d = driver_joint_gains(j.motor)
        if info is not None:
            tl = "제한 없음" if not math.isfinite(info.tau_lim) else f"{info.tau_lim:.2f} Nm"
            match = abs(info.kp - kp_d) / kp_d < 0.05 and abs(info.kd - kd_d) / kd_d < 0.05
            mark = "같음" if match else f"<span style='color:{C['warning']}'>다름</span>"
            self.gains.setText(f"게인 · 시뮬 Kp {info.kp:.1f} / Kd {info.kd:.2f} / 한계 {tl}<br>"
                               f"게인 · 드라이버 Kp {kp_d:.1f} / Kd {kd_d:.2f} → {mark}")
            self.gains.setToolTip(f"시뮬: {info.gain_src}\n드라이버: 코스 xdrive_config (setup_driver.py가 저장하는 값). "
                                  "CAN Simple 0.5.1로는 게인을 읽을 수 없어 저장값을 보여 줍니다.")
        else:
            self.gains.setText("시뮬 모델에 이 관절이 없습니다")
        self._sync_cal_widgets()
        self.joint_changed.emit(name)

    def _sync_cal_widgets(self):
        j = self.app.cfg.joint(self.name)
        for grp, val in ((self.dir_grp, j.direction), (self.ts_grp, j.torque_sign)):
            grp.blockSignals(True)
            grp.button(1 if val > 0 else 2).setChecked(True)
            grp.blockSignals(False)
        self._sync_dir_chk(j)
        self.ts_src.setText("(백업)" if j.torque_sign_src.startswith("백업") else f"({j.torque_sign_src})")
        self.ts_src.setToolTip(j.torque_sign_src)
        self.boot_spin.blockSignals(True)
        self.boot_spin.setValue(j.boot_ref_deg)
        self.boot_spin.blockSignals(False)

    def _sync_dir_chk(self, j):
        on = j.dir_checked is not None
        if self.dir_chk.isChecked() != on:
            self.dir_chk.blockSignals(True)
            self.dir_chk.setChecked(on)
            self.dir_chk.blockSignals(False)
        self.dir_chk.setText(f"실물로 확인함 ({j.dir_checked})" if on else "실물로 확인함")

    def refresh(self):
        """5~10 Hz: 글자 값."""
        app = self.app
        name = self.name
        j = app.cfg.joint(name)
        self._sync_dir_chk(j)        # 방향을 바꾸면 확인 표시가 지워짐
        ns = app.link.nodes[j.node]
        t = app.now()
        col, short = joint_state(app, name)
        self.val["state"].setText(f"<span style='color:{col}'>●</span> {short}")
        errs = [x for x in (P.decode_bits(ns.axis_error, P.AXIS_ERRORS),
                            ("motor " + P.decode_bits(ns.motor_error, P.MOTOR_ERRORS)) if ns.motor_error else "",
                            ("encoder " + P.decode_bits(ns.encoder_error, P.ENCODER_ERRORS))
                            if ns.encoder_error else "") if x]
        self.val["err"].setText(", ".join(errs) if errs else "없음")
        self.val["err"].setStyleSheet(f"color: {C['critical']};" if errs else "")
        qr, qt, qs = app.real_q(name), app.cmdr.target_q(name, t), app.sim.q(name)
        self.val["real"].setText(fmt_deg(qr))
        self.val["target"].setText(fmt_deg(qt) + ("  (이동 중)" if app.cmdr.get(name) and
                                                   app.cmdr.get(name).moving(t) else ""))
        self.val["sim"].setText(fmt_deg(qs))
        self.val["diff"].setText("—" if qr is None or qs is None else
                                 f"{math.degrees(qr - qs):+.2f}°" + ("" if j.calibrated else " (영점 없음)"))
        vr, vs = app.real_qd(name), app.sim.qd(name)
        self.val["vel"].setText(f"{'—' if vr is None else f'{math.degrees(vr):+.1f}'} / "
                                f"{'—' if vs is None else f'{math.degrees(vs):+.1f}'}")
        tr, ts = app.real_tau(name), app.sim.tau.get(name)
        self.val["tau"].setText(f"{'—' if tr is None else f'{tr:+.2f}'} / {'—' if ts is None else f'{ts:+.2f}'}")
        on = ns.online(t)
        self.val["iq"].setText("—" if ns.iq is None or not on else f"{ns.iq:+.2f} / {ns.iq_set:+.2f}")
        info = app.infos.get(name)
        self.val["range"].setText("모델에 없음" if info is None else "제한 없음" if info.lo is None else
                                  f"{math.degrees(info.lo):+.1f} ~ {math.degrees(info.hi):+.1f}°")
        cal = ("보정" + (" (팀)" if app.cfg.zero_source == "team" else "")) if j.calibrated else \
            f"<span style='color:{C['uncal']}'>미보정</span>"
        self.val["cal"].setText(f"{cal} · {j.direction:+d}")
        self.val["cal"].setToolTip(f"zero_turn {j.zero_turn:.5f} turn" if j.calibrated else "영점 없음")
        self.val["raw"].setText("—" if ns.pos is None or not on else f"{ns.pos:.3f} t  k{ns.k:+d}")

        connected = app.link.connected
        use_real = app.send_real and connected
        tg = app.cmdr.get(name)
        holding = tg is not None
        self.btn_on.setEnabled((on or not use_real) and not (use_real and ns.state == P.STATE_CLOSED_LOOP and
                                                              holding))
        self.btn_clear.setEnabled(connected and on)
        can_move = holding or not use_real
        for b in self.jog_btns + [self.rel_go]:
            b.setEnabled(can_move)
        abs_ok = can_move and (j.calibrated or not use_real)
        for b in (self.abs_go, self.abs_zero):
            b.setEnabled(abs_ok)
            b.setToolTip("" if abs_ok else "영점이 없거나 토크가 꺼져 있습니다")
        busy = holding and tg.real
        for b in (self.zero_btn, self.clear_zero_btn, self.dir_p, self.dir_m):
            b.setEnabled(not busy)
        self.zero_btn.setEnabled(not busy and on)
        if self.send_real.isChecked() != app.send_real:
            self.send_real.setChecked(app.send_real)
        self._refresh_sweep(connected, use_real)
        self._refresh_policy()
        self._refresh_zero_src()
        self.st_tab.refresh()
        self._refresh_imu()
        if app.walk.active or app.policy.active:     # 보행 중에는 관절별 명령·영점 변경을 막음 ('힘 풀기'는 그대로 → 중단)
            for b in [self.btn_on, self.btn_on_all, self.btn_zero_all_move, self.btn_clear, self.rel_go, self.abs_go,
                      self.abs_zero, self.zero_btn,
                      self.clear_zero_btn, self.dir_p, self.dir_m, self.dir_chk, self.dir_all_btn,
                      self.sweep_start_btn, self.zero_all_btn, self.send_real] + self.jog_btns:
                b.setEnabled(False)
        else:
            self.send_real.setEnabled(True)
            self.dir_chk.setEnabled(True)
            self.dir_all_btn.setEnabled(True)
            self.btn_on_all.setEnabled(True)
            self.btn_zero_all_move.setEnabled(True)
        if app.cfg.zero_source != "pc":              # 팀 영점을 쓰는 중에는 영점 편집을 잠금
            for b in (self.zero_btn, self.clear_zero_btn, self.zero_all_btn, self.sweep_start_btn):
                b.setEnabled(False)

    def refresh_plots(self):
        self.plots.update_data(self.app.series(self.name, self.plots.window))
        self.refresh_imu_plot()
