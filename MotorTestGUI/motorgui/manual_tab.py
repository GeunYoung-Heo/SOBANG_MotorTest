"""'수동조작' 탭 (2026-12-09): 방향키로 로봇을 움직인다 (RL 레포 2844e29 DEPLOY.md 17절).

Radxa가 RL 세션의 SwitchingWalkPolicy로 정책 두 개를 바꾼다. real_clamp12_stopturn의 policy.yaml에
switch_stand_policy: turn이 있어 규칙은 이렇다:
  real_clamp12_viblift   걷기 (선속도 명령이 있을 때)
  real_clamp12_stopturn  멈춤·서기·제자리 회전 (명령 0이거나 회전만 할 때 바로. 정책을 켤 때도 이 정책)
방향키 (이 탭이 보이고 GUI 창이 앞에 있을 때만, 누르고 있는 동안):
  ↑ 전진 (vx, 0, 0) · ← 왼쪽 회전 (0, 0, +wz) · → 오른쪽 회전 (0, 0, −wz)
  모두 떼면 명령 0 = 제자리에 서기 (stopturn이 발을 옮겨 두 발을 나란히 모으고 섬).
  여러 키를 함께 누르면 마지막에 누른 키를 따른다 (걸으며 도는 명령은 보내지 않음: 시뮬에서 검증 안 됨).
안전:
  - 창이 뒤로 가거나, 다른 탭으로 가거나, 대화상자가 뜨면 키를 모두 뗀 것으로 본다 (명령 0 = 서기).
  - '정책 켜기'는 늘 서기로 시작하고, 그때 누르고 있던 키는 무시한다 (다시 눌러야 움직임).
  - 화면의 ↑ ← → 버튼을 마우스로 누르고 있어도 같다 (떼면 서기).
시작·정책 켜기·멈춤·기록은 다른 탭과 같은 PolicyWalk(app.policy)를 쓴다 (kind "manual").
Esc는 어디서나 즉시 멈춤 + 모두 힘 풀기.
"""
import math

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtWidgets import (QApplication, QButtonGroup, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QMessageBox,
                               QPushButton, QRadioButton, QVBoxLayout, QWidget)

from .policy_walk import (CMD_STAND, KIND_KO, LEAN_OK_DEG, LOG_DIR, MANUAL_RATE_DEFAULT, MANUAL_RATES,
                          MANUAL_SPEED_DEFAULT, MANUAL_SPEEDS, MANUAL_STOP_POLICY, MANUAL_WALK_POLICY, POLICY_INFO,
                          STATE_KO, TILT_LIMIT_DEG, TRACK_LIMIT_DEG, TRACK_TIME_S, VBUS_STOP_V)
from .theme import C
from .walk import open_folder

# 방향키 → 동작. Down은 쓰지 않지만 이 탭에서는 먹어 둔다 (포커스가 있는 라디오 버튼의 선택이 바뀌지 않게)
ARROWS = {Qt.Key_Up: "up", Qt.Key_Left: "left", Qt.Key_Right: "right", Qt.Key_Down: None}
ACTION_KO = {"up": "전진", "left": "왼쪽 회전", "right": "오른쪽 회전", None: "서기"}


def _label(text="", name=None, tip=None):
    lb = QLabel(text)
    if name:
        lb.setObjectName(name)
    if tip:
        lb.setToolTip(tip)
    return lb


class _KeyFilter(QObject):
    """QApplication 전체의 방향키를 먼저 본다 (포커스가 어느 위젯에 있든). 탭이 키를 쓰지 않을 때는 그냥 넘긴다."""

    def __init__(self, tab):
        super().__init__(tab)
        self.tab = tab

    def eventFilter(self, obj, ev):
        t = ev.type()
        if t in (QEvent.KeyPress, QEvent.KeyRelease) and ev.key() in ARROWS and self.tab.keys_live():
            key = ARROWS[ev.key()]
            if key is not None and not ev.isAutoRepeat():
                if t == QEvent.KeyPress:
                    self.tab.press(key, "키")
                else:
                    self.tab.release(key)
            return True
        return False


class ManualTab(QWidget):
    def __init__(self, app, show, do):
        """show(text, error): 관절 패널 아래 알림 줄. do(fn, *args): 실행하고 오류면 알림."""
        super().__init__()
        self.app, self._show, self._do = app, show, do
        self._held = []                     # 누르고 있는 동작 (누른 순서), 마지막 것을 따름
        v = QVBoxLayout(self)
        v.setSpacing(6)

        head = _label(f"정책: <b>{MANUAL_WALK_POLICY}</b> (걷기) + <b>{MANUAL_STOP_POLICY}</b> (멈춤·서기·제자리 회전) · "
                      "Radxa가 명령에 따라 바로 바꿈 · 토크 한계 12 N·m (Radxa 목표 자르기)", None,
                      "RL 레포 2844e29 DEPLOY.md 17절. 선속도 명령(↑)이면 걷기 정책, 명령 0(키를 모두 뗌)이나 회전만 하면\n"
                      "바로 멈춤·서기·회전 정책. 걷던 중에 키를 떼면 걷기 정책이 걸음 중간에 넘겨주고, 멈춤 정책이 발을 옮겨\n"
                      "두 발을 나란히 모은 시작 자세로 섭니다. 정책을 켤 때도 멈춤·서기·회전 정책으로 섭니다.\n\n"
                      + POLICY_INFO.get(MANUAL_STOP_POLICY, ("", ""))[1] + "\n\n"
                      + POLICY_INFO.get(MANUAL_WALK_POLICY, ("", ""))[1])
        head.setWordWrap(True)
        v.addWidget(head)

        row = QHBoxLayout()
        self.start_btn = QPushButton("▶ 시작 (서기 자세로)")
        self.start_btn.setObjectName("primary")
        self.start_btn.setToolTip("Radxa에서 루프를 시작합니다: 지금 자세에서 서기 자세까지 4초 동안 옮기고 드라이버 PD로 유지합니다.\n"
                                  "정책은 아직 켜지지 않습니다 (발이 바닥에 닿은 뒤 '정책 켜기').")
        self.floor_btn = QPushButton("정책 켜기 (발 닿은 뒤)")
        self.floor_btn.setToolTip("서기 자세를 유지하는 중에, 발이 바닥에 닿고 하네스를 느슨하게 한 뒤 누릅니다.\n"
                                  f"{MANUAL_STOP_POLICY}가 명령 0(서기)으로 시작합니다. 그다음 방향키로 움직입니다.\n"
                                  "이때 누르고 있던 방향키는 무시합니다 (다시 눌러야 움직임).")
        self.stop_btn = QPushButton("■ 멈춤 · 힘 풀기")
        self.stop_btn.setObjectName("estop")
        self.stop_btn.setToolTip("정책을 바로 끝내고 모든 관절 IDLE (Esc와 같음)")
        self.open_btn = QPushButton("기록 폴더")
        for b in (self.start_btn, self.floor_btn, self.stop_btn):
            row.addWidget(b)
        row.addStretch(1)
        row.addWidget(self.open_btn)
        v.addLayout(row)

        # ---- 방향키
        gb = QGroupBox("방향키 (정책을 켠 뒤, 누르고 있는 동안) · ↑ 전진 · ← 왼쪽 회전 · → 오른쪽 회전 · 모두 떼면 서기")
        g = QGridLayout(gb)
        g.setHorizontalSpacing(8)
        g.setVerticalSpacing(6)
        self.key_btns = {}
        specs = {"up": ("↑ 전진", "앞으로 걷습니다 (아래 전진 속도, 옆·회전 0). 누르고 있는 동안만. 걷기 정책으로 바로 바뀝니다."),
                 "left": ("← 왼쪽 회전", "제자리에서 왼쪽으로 돕니다 (위에서 볼 때 반시계, wz +). 누르고 있는 동안만."),
                 "right": ("→ 오른쪽 회전", "제자리에서 오른쪽으로 돕니다 (위에서 볼 때 시계, wz −). 누르고 있는 동안만.")}
        for key, (text, tip) in specs.items():
            b = QPushButton(text)
            b.setMinimumHeight(44)
            b.setFocusPolicy(Qt.NoFocus)
            f = b.font()
            f.setBold(True)
            f.setPointSizeF(f.pointSizeF() + 2)
            b.setFont(f)
            b.setToolTip(tip + "\n키보드 방향키나 이 버튼을 마우스로 누르고 있어도 같습니다.")
            b.pressed.connect(lambda kk=key: self.press(kk, "마우스"))
            b.released.connect(lambda kk=key: self.release(kk))
            self.key_btns[key] = b
        self.stand_ind = _label("■ 서기", None, "방향키를 모두 떼면 명령 0: 멈춤·서기·회전 정책이 제자리에 섭니다\n"
                                               "(정책이 켜진 채 균형을 잡음. 정책을 끄려면 아래 'PD로 서기'나 '멈춤').")
        self.stand_ind.setAlignment(Qt.AlignCenter)
        self.stand_ind.setMinimumHeight(44)
        f = self.stand_ind.font()
        f.setBold(True)
        f.setPointSizeF(f.pointSizeF() + 2)
        self.stand_ind.setFont(f)
        g.addWidget(self.key_btns["up"], 0, 1)
        g.addWidget(self.key_btns["left"], 1, 0)
        g.addWidget(self.stand_ind, 1, 1)
        g.addWidget(self.key_btns["right"], 1, 2)
        for c in range(3):
            g.setColumnStretch(c, 1)

        sp = QHBoxLayout()
        sp.setSpacing(6)
        sp.addWidget(_label("전진 속도", None, "↑를 누르는 동안의 앞으로 속도. DEPLOY 17절: 첫 멈춤은 0.1–0.2 m/s에서.\n"
                                            "걷는 중에 바꾸면 바로 Radxa로 갑니다."))
        self.speed_group, self.speed_btns = self._radios(sp, MANUAL_SPEEDS, MANUAL_SPEED_DEFAULT, "m/s",
                                                         lambda r: f"{r:g} m/s", "up")
        g.addLayout(sp, 2, 0, 1, 3)
        rt = QHBoxLayout()
        rt.setSpacing(6)
        rt.addWidget(_label("회전 속도", None, "←/→를 누르는 동안의 회전 속도 (rad/s). DEPLOY 17절: 실물 첫 회전은 0.3,\n"
                                            "그다음 0.2와 0.6. 시뮬: 0.2 → 0.14–0.21, 0.3 → 0.23–0.29, 0.6 → 0.51 rad/s.\n"
                                            "회전 중에 바꾸면 바로 Radxa로 갑니다."))
        self.rate_group, self.rate_btns = self._radios(rt, MANUAL_RATES, MANUAL_RATE_DEFAULT, "rad/s",
                                                       lambda r: f"{r:g} rad/s = {math.degrees(r):.0f}°/s", "turn")
        g.addLayout(rt, 3, 0, 1, 3)

        pd = QHBoxLayout()
        pd.addStretch(1)
        self.pd_btn = QPushButton("◼ 정책 끄고 PD로 서기")
        self.pd_btn.setFocusPolicy(Qt.NoFocus)
        self.pd_btn.setToolTip("정책을 끄고 1초 동안 서기 자세로 돌아가 드라이버 PD로 버팁니다 (힘은 풀지 않음).\n"
                               "11-25 실물: 4번 중 2번은 그 1초 동안 몸통이 앞으로 약 18° 숙었습니다.\n"
                               "다시 시작하려면 '정책 켜기'. 보통의 정지는 방향키를 떼는 것 (정책이 균형을 잡음).")
        pd.addWidget(self.pd_btn)
        g.addLayout(pd, 4, 0, 1, 3)
        v.addWidget(gb)

        self.status = _label("", None)
        self.status.setWordWrap(True)
        self.status.setTextInteractionFlags(Qt.TextSelectableByMouse)
        v.addWidget(self.status)

        note = _label("시험 순서 (RL DEPLOY 17절): ① 정책 켜고 키를 떼고 10초 서기 → ② ← 0.3 rad/s 6초 → 떼기 → "
                      "→ 0.3 rad/s 6초 → 떼기, 그다음 0.2와 0.6도 같은 순서 → ③ ↑ 0.1 m/s 6초 → 떼기 6초 → "
                      "↑ 0.2 m/s 6초 → 떼기 6초. 볼 것: 멈춘 뒤 두 발의 앞뒤 어긋남·폭 (자나 위에서 찍은 영상, "
                      "기준 ±1 cm), 회전 중 양발이 모두 들리는지 (옆 영상), 몸통이 자리 잡는 시간 (시뮬 0.3–0.5 s). "
                      "앞·옆·위에서 영상을 찍어 주세요. "
                      f"자동 정지: 기울기 {TILT_LIMIT_DEG:g}°, 추종 오차 {TRACK_LIMIT_DEG:g}°·{TRACK_TIME_S:g}초, "
                      f"버스 전압 {VBUS_STOP_V:g} V 미만. 창이 뒤로 가거나 다른 탭으로 가면 키를 뗀 것으로 봅니다 (서기). "
                      "yaw는 자이로 적분이라 천천히 흐릅니다. "
                      "기록: logs/policy_walk_날짜_시각_real_clamp12_viblift+stopturn_12Nm/ (turns.json = 회전마다 실측 속도).",
                      "muted")
        note.setWordWrap(True)
        v.addWidget(note)
        v.addStretch(1)

        self.start_btn.clicked.connect(self._start)
        self.floor_btn.clicked.connect(self._floor)
        self.stop_btn.clicked.connect(lambda: self.app.idle_all("수동조작 '멈춤' 버튼"))
        self.open_btn.clicked.connect(lambda: open_folder(self.app.policy.log_dir or LOG_DIR))
        self.pd_btn.clicked.connect(self._pd_stand)
        self._filter = _KeyFilter(self)
        qa = QApplication.instance()
        qa.installEventFilter(self._filter)
        qa.applicationStateChanged.connect(lambda _s: self.release_all("GUI 창이 뒤로 감"))
        qa.focusWindowChanged.connect(lambda _w: self.release_all("다른 창으로 포커스가 감"))
        self.refresh()

    def _radios(self, layout, values, default, unit, tip, which):
        group = QButtonGroup(self)
        btns = {}
        for r in values:
            rb = QRadioButton(f"{r:g}")
            rb.setToolTip(tip(r))
            rb.setFocusPolicy(Qt.NoFocus)
            rb.setChecked(r == default)
            group.addButton(rb)
            btns[r] = rb
            rb.toggled.connect(lambda on, _w=which: on and self._resend(_w))
            layout.addWidget(rb)
        layout.addWidget(_label(unit, "muted"))
        layout.addStretch(1)
        return group, btns

    # ------------------------------------------------------------------ 키
    def keys_live(self):
        """방향키를 이 탭이 쓰는가: 탭이 보이고 GUI 메인 창이 앞에 있을 때 (대화상자가 떠 있으면 아님)."""
        return self.isVisible() and self.window().isActiveWindow()

    def press(self, key, src):
        if key in self._held:
            return
        self._held.append(key)
        self._apply(f"{ACTION_KO[key]} ({src})")

    def release(self, key):
        if key not in self._held:
            return
        self._held.remove(key)
        self._apply()

    def release_all(self, why=""):
        if not self._held:
            return
        self._held.clear()
        for b in self.key_btns.values():          # 마우스로 누른 버튼도 놓은 것으로
            if b.isDown():
                b.setDown(False)
        if why and self._mine() and self.app.policy.state == "walk":
            self._show(f"방향키를 놓은 것으로 봄 ({why}) → 서기", False)
        self._apply()

    def hideEvent(self, ev):
        self.release_all("다른 탭으로 감")
        super().hideEvent(ev)

    def action(self):
        """지금 따르는 동작: 'up' / 'left' / 'right' / None (서기)."""
        return self._held[-1] if self._held else None

    def speed(self):
        return next((r for r, b in self.speed_btns.items() if b.isChecked()), MANUAL_SPEED_DEFAULT)

    def rate(self):
        return next((r for r, b in self.rate_btns.items() if b.isChecked()), MANUAL_RATE_DEFAULT)

    def command_for(self, key):
        vx, w = round(self.speed(), 3), self.rate()
        return {"up": ([vx, 0.0, 0.0], f"전진 {vx:.2f} m/s"),
                "left": ([0.0, 0.0, w], f"왼쪽 회전 {w:g} rad/s"),
                "right": ([0.0, 0.0, -w], f"오른쪽 회전 {w:g} rad/s"),
                None: (list(CMD_STAND), "서기")}[key]

    def _mine(self):
        pw = self.app.policy
        return pw.active and pw.kind == "manual"

    def _apply(self, why=None):
        """누른 키에 맞는 명령을 Radxa로 (정책이 켜져 있을 때만, 바뀌었을 때만)."""
        self._sync_keys()
        pw = self.app.policy
        if not self._mine() or pw.state != "walk":
            if why and self._held:
                self._show("정책을 켠 뒤에 방향키로 움직입니다 (시작 → 발이 닿으면 '정책 켜기')", True)
            return
        v, label = self.command_for(self.action())
        if v == pw.command and label == pw.cmd_label:
            return
        if self._do(pw.set_command, v, label) is None:
            self._show(f"명령: {label}", False)

    def _resend(self, which):
        """속도를 바꾸면 지금 그 동작 중일 때만 새 값으로 다시 보냄."""
        a = self.action()
        if which == "up" and a == "up" or which == "turn" and a in ("left", "right"):
            self._apply()

    # ------------------------------------------------------------------ 버튼
    def _floor(self):
        pw = self.app.policy
        warn = pw.floor_check()
        if warn and QMessageBox.question(
                self, "정책 켜기", warn + ".\n\n그래도 정책을 켤까요?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        self._held.clear()                      # 정책은 서기로 시작: 누르고 있던 키는 무시 (다시 눌러야 움직임)
        self._do(pw.floor)
        self._sync_keys()

    def _pd_stand(self):
        self._held.clear()
        self._do(self.app.policy.stand)
        self._sync_keys()

    def _start(self):
        pw = self.app.policy
        probs = pw.preflight("manual")
        if probs:
            self._show("수동조작을 시작할 수 없습니다: " + " / ".join(probs), True)
            return
        notes = pw.notes("manual")
        text = ("Radxa에서 수동조작을 시작합니다.\n\n"
                f"· 정책: {MANUAL_WALK_POLICY} (걷기) + {MANUAL_STOP_POLICY} (멈춤·서기·회전), Radxa가 명령에 따라 바로 바꿈\n"
                f"· 영점: {self.app.zero_source_label()}\n"
                "· 지금 자세에서 서기 자세(무릎 22.9°)까지 4초 동안 움직이고 유지합니다.\n"
                "· 정책은 '정책 켜기'를 눌러야 켜지고, 서기(명령 0)로 시작합니다 (발이 바닥에 닿은 뒤, 하네스를 느슨하게).\n"
                f"· 그다음 방향키를 누르고 있는 동안: ↑ 전진 {self.speed():g} m/s · ← / → 회전 {self.rate():g} rad/s. "
                "모두 떼면 서기.\n"
                "· 창이 뒤로 가거나 다른 탭으로 가면 키를 뗀 것으로 봅니다 (서기).\n"
                "· 토크 한계 12 N·m (정책이 학습한 Radxa 목표 자르기)\n"
                f"· 자동 정지: 기울기 {TILT_LIMIT_DEG:g}°, 추종 오차 {TRACK_LIMIT_DEG:g}°·{TRACK_TIME_S:g}초, "
                f"버스 전압 {VBUS_STOP_V:g} V 미만\n"
                "· Esc = 즉시 멈춤 + 모두 힘 풀기\n\n"
                f"로봇이 하네스에 걸려 있고 ({TILT_LIMIT_DEG:g}° 넘게 기울면 하네스가 받치는 길이), 걷고 돌 공간이 비어 있고, "
                "전원 차단 스위치 담당이 준비됐나요?")
        if notes:
            text += "\n\n주의:\n· " + "\n· ".join(notes)
        if QMessageBox.question(self, "수동조작 시작", text) != QMessageBox.Yes:
            return
        err = pw.start("manual")
        if err:
            self._show(err, True)
        else:
            self._show("수동조작 시작: 서기 자세로 이동 중", False)

    # ------------------------------------------------------------------ 표시
    def _sync_keys(self):
        pw = self.app.policy
        on = self._mine() and pw.state == "walk"
        a = self.action()
        for key, b in self.key_btns.items():
            col = C["good"] if key == "up" else C["real"]
            lit = key == a
            b.setStyleSheet(f"QPushButton {{ background-color: {col}; color: white; border: 2px solid {col}; }}"
                            if lit and on else
                            f"QPushButton {{ border: 2px solid {col}; }}" if lit else "")
        stand_lit = on and a is None
        self.stand_ind.setStyleSheet(
            f"QLabel {{ background-color: {C['good']}; color: white; border: 2px solid {C['good']}; border-radius: 4px; }}"
            if stand_lit else f"QLabel {{ border: 1px solid {C['muted']}; border-radius: 4px; color: {C['muted']}; }}")

    def refresh(self):
        app, pw = self.app, self.app.policy
        if self._held and not self.keys_live():     # 키를 놓친 경우 대비 (창 전환 신호가 없을 때)
            self.release_all("탭이나 창이 바뀜")
        st = pw.state
        mine = self._mine()
        other = pw.active and not mine
        self.start_btn.setEnabled(not pw.active)
        self.floor_btn.setEnabled(mine and st == "hold")
        self.stop_btn.setEnabled(pw.active)
        self.pd_btn.setEnabled(mine and st == "walk")
        for b in self.key_btns.values():
            b.setEnabled(not other)
        self._sync_keys()
        lines = []
        if other:
            lines.append(f"<span style='color:{C['warning']}'>'{KIND_KO.get(pw.kind, pw.kind)}' 탭에서 실행 중입니다 "
                         f"({pw.policy_name}). 이 탭의 방향키는 쓰지 않습니다.</span>")
        if mine or not pw.active:
            col = {"walk": C["real"], "hold": C["good"], "ramp": C["warning"], "starting": C["warning"],
                   "stand": C["warning"], "stopped": C["muted"], "error": C["critical"]}.get(st, C["muted"])
            shown = st if (mine or st in ("stopped", "error")) and pw.kind == "manual" else "idle"
            head = f"<span style='color:{col}'>●</span> <b>{STATE_KO.get(shown, shown)}</b>"
            s = pw.status if mine else {}
            if shown == "ramp":
                head += f" {100 * float(s.get('ramp', 0.0)):.0f}%"
            if mine:
                head += f"  <span style='color:{C['serious']}'><b>비상: Esc</b> = 즉시 멈춤 + 모두 힘 풀기</span>"
            lines.append(head)
        snap = app.link.imu.snapshot()
        w = snap.get("w")
        yaw_rate = None if w is None or snap.get("age") is None or snap["age"] > 0.5 else float(w[2])
        if mine and st == "hold":
            ln = pw.lean()
            lean = ("IMU 자세 없음" if ln is None else
                    f"IMU 앞 숙임 <span style='color:{C['good'] if abs(ln[0]) <= LEAN_OK_DEG else C['warning']}'>"
                    f"<b>{ln[0]:+.1f}°</b></span> (기준 {LEAN_OK_DEG:g}° 안) · 오른쪽 {ln[1]:+.1f}°")
            lines.append(f"<b>발이 바닥에 닿으면 하네스를 느슨하게 하고 '정책 켜기'</b> → 서기(명령 0)로 시작 · {lean}")
        if mine and st == "walk":
            mcol = C["real"] if pw.mode == "turn" else C["good"]
            lines.append(f"지금 명령 <b>{pw.cmd_label}</b> · Radxa가 돌리는 정책 "
                         f"<span style='color:{mcol}'><b>{pw.mode_ko()}</b></span>"
                         + (f" · 정책 {app.now() - pw.floor_t:.1f} s" if pw.floor_t else ""))
            tl = pw.turn_live()
            if tl is not None:
                dur, total, r = tl
                lines.append(f"회전 중 {dur:.1f} s · yaw {'—' if total is None else f'{total:+.0f}°'} (회전 방향 기준) · "
                             f"실측 {'재는 중' if r is None else f'{r:.2f} rad/s'} (명령 {abs(pw.command[2]):g})")
        elif not pw.active and self._held:
            lines.append(f"누른 키: {ACTION_KO[self.action()]} (정책이 꺼져 있어 보내지 않음)")
        if mine:
            yaw = pw.heading.yaw
            yaw_txt = ("" if yaw is None or pw.yaw_floor is None else f"yaw (정책 켠 뒤) {yaw - pw.yaw_floor:+.1f}° · ")
            lines.append(yaw_txt + "yaw 각속도 " + ("—" if yaw_rate is None else f"{yaw_rate:+.2f} rad/s") + " (+ = 왼쪽)")
            s = pw.status
            if s:
                vb = pw.vbus_min
                lines.append(f"기울기 {s.get('tilt', 0):.1f}° / {TILT_LIMIT_DEG:g}° · 주기 {s.get('period_ms', 0):.1f} ms · "
                             f"12 N·m 한계 잘림 {s.get('clamped_joints', 0)}개 (누적 {100 * float(s.get('clamp_frac') or 0):.0f}%) · "
                             f"추종 오차 {s.get('track_err_deg', 0):.0f}° (최대 {s.get('track_err_max_deg', 0):.0f}°) · 버스 전압 최저 "
                             + (f"<span style='color:{C['good'] if vb[1] >= VBUS_STOP_V + 1.0 else C['warning']}'>"
                                f"{vb[1]:.1f} V</span>" if vb else "읽는 중")
                             + (f" · <span style='color:{C['warning']}'>엔코더 놓침 {s['miss']}</span>" if s.get("miss") else ""))
        elif not pw.active:
            lines.append("IMU yaw 각속도 " + ("—" if yaw_rate is None else f"{yaw_rate:+.2f} rad/s")
                         + " (+ = 왼쪽: 시작 전에 몸통을 손으로 왼쪽으로 돌려 +가 나오는지 확인)")
        if pw.kind == "manual" and pw.turns:
            rows = []
            for t in pw.turns[-6:]:
                r = "?" if t["rate_meas"] is None else f"{t['rate_meas']:.2f}"
                after = (f" · 멈춘 뒤 6 s yaw {t['back6']:+.1f}°" if t.get("back6") is not None else "")
                rows.append(f"{t['label']}: {t['dur']:.1f} s, 실측 {r} rad/s{after}")
            lines.append(f"<span style='color:{C['ink2']}'>회전 기록 (최근 {len(rows)}개):<br>" + "<br>".join(rows) + "</span>")
        if pw.kind == "manual" and st in ("stopped", "error") and pw.reason:
            lines.append(f"<span style='color:{C['critical'] if st == 'error' else C['ink2']}'>"
                         f"{'멈춘 이유' if st == 'stopped' else '이유'}: {pw.reason}</span>")
        if pw.kind == "manual" and pw.fetch_note:
            lines.append(f"<span style='color:{C['muted']}'>{pw.fetch_note}</span>")
        if not pw.active:
            probs = pw.preflight("manual")
            notes = pw.notes("manual")
            if probs:
                lines.append(f"<span style='color:{C['warning']}'>⚠ " + "<br>⚠ ".join(probs) + "</span>")
            else:
                lines.append(f"시작 준비 완료: Radxa 경유, 12개 관절, IMU 확인 · {MANUAL_WALK_POLICY} + {MANUAL_STOP_POLICY}")
            if notes:
                lines.append(f"<span style='color:{C['muted']}'>※ " + "<br>※ ".join(notes) + "</span>")
        self.status.setText("<br>".join(lines))
