"""'서기·회전' 탭 (2026-11-30): 보행 · 서기 · 왼쪽 회전 · 오른쪽 회전 버튼으로 정책 전환을 시험한다.

Radxa가 RL 세션의 SwitchingWalkPolicy로 정책 두 개를 바꾼다 (RL 레포 487d7f7, DEPLOY.md 15절):
  real_clamp12       서기·보행 (명령 0이면 서 있고, 선속도 명령이면 걷는다)
  real_clamp12_turn  제자리 회전 (회전만 하는 명령일 때)
버튼은 명령만 정한다. 어느 정책이 도는지는 Radxa가 규칙대로 정하고 상태로 알려 준다 (회전 명령 → 회전 정책,
선속도 명령 → 바로 서기·보행 정책, 명령 0이 1.5 s 이어짐 → 서기·보행 정책).
시작·정책 켜기·멈춤·기록은 '정책 보행' 탭과 같은 PolicyWalk(app.policy)를 쓴다 (kind "standturn").
키: W 보행 · S 서기 · A 왼쪽 · D 오른쪽 (이 탭이 보일 때, 정책 중에만). Esc는 어디서나 즉시 멈춤 + 모두 힘 풀기.
"""
import math

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QButtonGroup, QDoubleSpinBox, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QMessageBox,
                               QPushButton, QRadioButton, QVBoxLayout, QWidget)

from .policy_walk import (CMD_STAND, KIND_KO, LEAN_OK_DEG, LOG_DIR, MODE_KO, POLICY_INFO, SIM_BACK_1S, SIM_BACK_6S,
                          STATE_KO, SWITCH_HOLD_S, SWITCH_WALK_POLICY, TILT_LIMIT_DEG, TRACK_LIMIT_DEG, TRACK_TIME_S,
                          TURN_DEFAULT, TURN_POLICY, TURN_RATES, VBUS_STOP_V, WALK_SPEED_DEFAULT, WALK_SPEED_MAX,
                          WALK_SPEED_MIN, is_turn)
from .theme import C
from .walk import open_folder


def _label(text="", name=None, tip=None):
    lb = QLabel(text)
    if name:
        lb.setObjectName(name)
    if tip:
        lb.setToolTip(tip)
    return lb


def command_kind(v):
    """명령 → 버튼 이름 (walk / stand / left / right)."""
    if is_turn(v):
        return "left" if v[2] > 0 else "right"
    if abs(v[0]) >= 0.01 or abs(v[1]) >= 0.01:
        return "walk"
    return "stand"


class StandTurnTab(QWidget):
    def __init__(self, app, show, do):
        """show(text, error): 관절 패널 아래 알림 줄. do(fn, *args): 실행하고 오류면 알림."""
        super().__init__()
        self.app, self._show, self._do = app, show, do
        v = QVBoxLayout(self)
        v.setSpacing(6)

        lim = POLICY_INFO.get(TURN_POLICY, ("", ""))
        head = _label(f"정책: <b>{SWITCH_WALK_POLICY}</b> (서기·보행) + <b>{TURN_POLICY}</b> (제자리 회전) · "
                      "Radxa가 명령에 따라 바꿈 · 토크 한계 12 N·m (Radxa 목표 자르기)", None,
                      "RL 레포 487d7f7 DEPLOY.md 15절. 회전만 하는 명령이면 회전 정책, 회전 중 보행 명령이 오면 바로,\n"
                      f"서기(명령 0)가 {SWITCH_HOLD_S:g}초 이어지면 서기·보행 정책으로 돌아갑니다. 바꿀 때 직전 행동을 넘겨 줘서\n"
                      "관측이 끊기지 않습니다.\n\n" + lim[1])
        head.setWordWrap(True)
        v.addWidget(head)

        row = QHBoxLayout()
        self.start_btn = QPushButton("▶ 시작 (서기 자세로)")
        self.start_btn.setObjectName("primary")
        self.start_btn.setToolTip("Radxa에서 루프를 시작합니다: 지금 자세에서 서기 자세까지 4초 동안 옮기고 드라이버 PD로 유지합니다.\n"
                                  "정책은 아직 켜지지 않습니다 (발이 바닥에 닿은 뒤 '정책 켜기').")
        self.floor_btn = QPushButton("정책 켜기 (발 닿은 뒤)")
        self.floor_btn.setToolTip("서기 자세를 유지하는 중에, 발이 바닥에 닿고 하네스를 느슨하게 한 뒤 누릅니다.\n"
                                  f"{SWITCH_WALK_POLICY}가 명령 0(서기)으로 시작합니다. 그다음 아래 버튼으로 보행·서기·회전.")
        self.stop_btn = QPushButton("■ 멈춤 · 힘 풀기")
        self.stop_btn.setObjectName("estop")
        self.stop_btn.setToolTip("정책을 바로 끝내고 모든 관절 IDLE (Esc와 같음)")
        self.open_btn = QPushButton("기록 폴더")
        for b in (self.start_btn, self.floor_btn, self.stop_btn):
            row.addWidget(b)
        row.addStretch(1)
        row.addWidget(self.open_btn)
        v.addLayout(row)

        # ---- 명령 버튼
        gb = QGroupBox("명령 (정책을 켠 뒤) · 키 W 보행 · S 서기 · A 왼쪽 · D 오른쪽")
        g = QGridLayout(gb)
        g.setHorizontalSpacing(8)
        g.setVerticalSpacing(6)
        self.cmd_btns = {}
        specs = {"walk": ("▲ 보행", "W", "앞으로 걷습니다 (아래 보행 속도, 옆·회전 0). 회전 중에 누르면 바로 서기·보행 정책으로 바뀝니다."),
                 "stand": ("■ 서기", "S", f"명령 0: 정책이 켜진 채 제자리에 섭니다. 회전 뒤면 {SWITCH_HOLD_S:g}초 동안 회전 정책이 방향을 잡고,\n"
                                         f"그 뒤 {SWITCH_WALK_POLICY}로 돌아갑니다. 정책을 끄는 것이 아닙니다 (그건 아래 'PD로 서기')."),
                 "left": ("↶ 왼쪽", "A", "제자리에서 왼쪽으로 돕니다 (위에서 볼 때 반시계, wz +). 회전 정책으로 바뀌고 바로 발을 듭니다."),
                 "right": ("↷ 오른쪽", "D", "제자리에서 오른쪽으로 돕니다 (위에서 볼 때 시계, wz −). 회전 정책으로 바뀌고 바로 발을 듭니다.")}
        self.cmd_group = QButtonGroup(self)
        self.cmd_group.setExclusive(True)
        for key, (text, k, tip) in specs.items():
            b = QPushButton(f"{text}  ({k})")
            b.setCheckable(True)
            b.setMinimumHeight(40)
            f = b.font()
            f.setBold(True)
            f.setPointSizeF(f.pointSizeF() + 1.5)
            b.setFont(f)
            b.setToolTip(tip)
            col = C["real"] if key in ("left", "right") else C["good"]      # 지금 명령: 회전 파랑, 서기·보행 초록
            b.setStyleSheet(f"QPushButton:checked {{ background-color: {col}; color: white; border: 2px solid {col}; }}")
            b.clicked.connect(lambda _=False, kk=key: self.command(kk))
            self.cmd_group.addButton(b)
            self.cmd_btns[key] = b
        g.addWidget(self.cmd_btns["walk"], 0, 1)
        g.addWidget(self.cmd_btns["left"], 1, 0)
        g.addWidget(self.cmd_btns["stand"], 1, 1)
        g.addWidget(self.cmd_btns["right"], 1, 2)
        for c in range(3):
            g.setColumnStretch(c, 1)

        sp = QHBoxLayout()
        sp.setSpacing(6)
        sp.addWidget(_label("보행 속도", None, f"앞으로 {WALK_SPEED_MIN:g}~{WALK_SPEED_MAX:g} m/s. 걷는 중에 바꾸면 바로 Radxa로 갑니다.\n"
                                            "11-25 실물: 0.1에서는 거의 제자리, 0.2에서 잘 걸음."))
        self.vx = QDoubleSpinBox()
        self.vx.setRange(WALK_SPEED_MIN, WALK_SPEED_MAX)
        self.vx.setSingleStep(0.05)
        self.vx.setDecimals(2)
        self.vx.setSuffix(" m/s")
        self.vx.setKeyboardTracking(False)
        self.vx.setValue(WALK_SPEED_DEFAULT)
        sp.addWidget(self.vx)
        sp.addStretch(1)
        g.addLayout(sp, 2, 0, 1, 3)
        rt = QHBoxLayout()
        rt.setSpacing(6)
        rt.addWidget(_label("회전 속도", None, "제자리 회전 속도 (rad/s). 시험 순서 (DEPLOY 15절): 0.2 → 0.1 (소화 조준 속도).\n"
                                            "0.4는 시뮬에서만 봤습니다. 회전 중에 바꾸면 바로 Radxa로 갑니다."))
        self.rate_group = QButtonGroup(self)
        self.rate_btns = {}
        for r in TURN_RATES:
            rb = QRadioButton(f"{r:g}")
            rb.setToolTip(f"{r:g} rad/s = {math.degrees(r):.0f}°/s")
            rb.setChecked(r == TURN_DEFAULT)
            self.rate_group.addButton(rb)
            self.rate_btns[r] = rb
            rb.toggled.connect(lambda on, _r=r: on and self._resend("turn"))
            rt.addWidget(rb)
        rt.addWidget(_label("rad/s", "muted"))
        rt.addStretch(1)
        g.addLayout(rt, 3, 0, 1, 3)

        pd = QHBoxLayout()
        pd.addStretch(1)
        self.pd_btn = QPushButton("◼ 정책 끄고 PD로 서기")
        self.pd_btn.setToolTip("정책을 끄고 1초 동안 서기 자세로 돌아가 드라이버 PD로 버팁니다 (힘은 풀지 않음, '정책 보행' 탭의\n"
                               "'제자리에 서기'와 같음). 11-25 실물: 4번 중 2번은 그 1초 동안 몸통이 앞으로 약 18° 숙었습니다.\n"
                               "다시 시작하려면 '정책 켜기' (서기로 시작). 보통의 정지는 위 '서기' 버튼 (정책이 균형을 잡음).")
        pd.addWidget(self.pd_btn)
        g.addLayout(pd, 4, 0, 1, 3)
        v.addWidget(gb)

        self.status = _label("", None)
        self.status.setWordWrap(True)
        self.status.setTextInteractionFlags(Qt.TextSelectableByMouse)
        v.addWidget(self.status)

        note = _label("시험 순서 (RL DEPLOY 15절): ① 서기 10초 → ② 왼쪽 회전 0.2 rad/s 5초 → 서기 → 오른쪽 5초 → 서기 "
                      "(각 서기 뒤 6초 동안 몸통 yaw 되돌아감을 봄; GUI가 1 s·6 s 값을 기록) → ③ 0.1 rad/s로 같은 순서 → "
                      "④ 보행 → 서기 → 회전 → 보행 (전환할 때 흔들림). "
                      "회전 정책은 회전을 시작하면 바로 발을 들고 (무릎 목표 25–35°, 토크는 12 N·m 안), 서 있을 때도 발을 조금씩 "
                      "뗍니다. 회전이 끝나면 '서기'를 눌러 두면 1.5초 뒤 real_clamp12로 돌아갑니다. 위에서 영상을 찍어 주세요. "
                      f"자동 정지: 기울기 {TILT_LIMIT_DEG:g}°, 추종 오차 {TRACK_LIMIT_DEG:g}°·{TRACK_TIME_S:g}초, "
                      f"버스 전압 {VBUS_STOP_V:g} V 미만. yaw는 자이로 적분이라 천천히 흐릅니다 (몇 초 동안의 변화만 믿을 것). "
                      "기록: logs/policy_walk_날짜_시각_real_clamp12+turn_12Nm/ (turns.json = 회전마다 실측 속도·되돌아감).",
                      "muted")
        note.setWordWrap(True)
        v.addWidget(note)
        v.addStretch(1)

        self.start_btn.clicked.connect(self._start)
        self.floor_btn.clicked.connect(self._floor)
        self.stop_btn.clicked.connect(lambda: self.app.idle_all("서기·회전 '멈춤' 버튼"))
        self.open_btn.clicked.connect(lambda: open_folder(self.app.policy.log_dir or LOG_DIR))
        self.pd_btn.clicked.connect(lambda: self._do(self.app.policy.stand))
        self.vx.valueChanged.connect(lambda _=0.0: self._resend("walk"))
        self._keys = []
        for key, kk in (("walk", Qt.Key_W), ("stand", Qt.Key_S), ("left", Qt.Key_A), ("right", Qt.Key_D)):
            sc = QShortcut(QKeySequence(kk), self)
            sc.setContext(Qt.ApplicationShortcut)
            sc.activated.connect(lambda kk2=key: self._key(kk2))
            self._keys.append(sc)
        self.refresh()

    # ------------------------------------------------------------------ 명령
    def rate(self):
        return next((r for r, b in self.rate_btns.items() if b.isChecked()), TURN_DEFAULT)

    def _cmd_for(self, key):
        vx, w = round(self.vx.value(), 3), self.rate()
        return {"walk": ([vx, 0.0, 0.0], f"보행 {vx:.2f} m/s"),
                "stand": (list(CMD_STAND), "서기"),
                "left": ([0.0, 0.0, w], f"왼쪽 회전 {w:g} rad/s"),
                "right": ([0.0, 0.0, -w], f"오른쪽 회전 {w:g} rad/s")}[key]

    def _mine(self):
        pw = self.app.policy
        return pw.active and pw.kind == "standturn"

    def command(self, key):
        pw = self.app.policy
        if not self._mine() or pw.state != "walk":
            self._show("정책을 켠 뒤에 명령합니다 (시작 → 발이 닿으면 '정책 켜기')", True)
            self._sync_buttons()
            return
        v, label = self._cmd_for(key)
        if self._do(pw.set_command, v, label) is None:
            self._show(f"명령: {label}", False)
        self._sync_buttons()

    def _resend(self, which):
        """속도를 바꾸면 지금 그 명령 중일 때만 새 값으로 다시 보냄."""
        pw = self.app.policy
        if not self._mine() or pw.state != "walk":
            return
        cur = command_kind(pw.command)
        if which == "walk" and cur == "walk" or which == "turn" and cur in ("left", "right"):
            self.command(cur)

    def _key(self, key):
        if not self.isVisible() or not self.cmd_btns[key].isEnabled():
            return
        self.command(key)

    def _floor(self):
        pw = self.app.policy
        warn = pw.floor_check()
        if warn and QMessageBox.question(
                self, "정책 켜기", warn + ".\n\n그래도 정책을 켤까요?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        self._do(pw.floor)

    def _start(self):
        pw = self.app.policy
        probs = pw.preflight("standturn")
        if probs:
            self._show("서기·회전을 시작할 수 없습니다: " + " / ".join(probs), True)
            return
        notes = pw.notes("standturn")
        text = ("Radxa에서 서기·회전 시험을 시작합니다.\n\n"
                f"· 정책: {SWITCH_WALK_POLICY} (서기·보행) + {TURN_POLICY} (제자리 회전), Radxa가 명령에 따라 바꿈\n"
                f"· 영점: {self.app.zero_source_label()}\n"
                "· 지금 자세에서 서기 자세(무릎 22.9°)까지 4초 동안 움직이고 유지합니다.\n"
                "· 정책은 '정책 켜기'를 눌러야 켜지고, 서기(명령 0)로 시작합니다 (발이 바닥에 닿은 뒤, 하네스를 느슨하게).\n"
                "· 그다음 버튼(또는 W/S/A/D)으로 보행·서기·왼쪽·오른쪽 회전.\n"
                "· 회전을 시작하면 바로 발을 듭니다. 토크 한계 12 N·m (정책이 학습한 Radxa 목표 자르기)\n"
                f"· 자동 정지: 기울기 {TILT_LIMIT_DEG:g}°, 추종 오차 {TRACK_LIMIT_DEG:g}°·{TRACK_TIME_S:g}초, "
                f"버스 전압 {VBUS_STOP_V:g} V 미만\n"
                "· Esc = 즉시 멈춤 + 모두 힘 풀기\n\n"
                f"로봇이 하네스에 걸려 있고 ({TILT_LIMIT_DEG:g}° 넘게 기울면 하네스가 받치는 길이), 돌 공간이 비어 있고, "
                "전원 차단 스위치 담당이 준비됐나요?")
        if notes:
            text += "\n\n주의:\n· " + "\n· ".join(notes)
        if QMessageBox.question(self, "서기·회전 시작", text) != QMessageBox.Yes:
            return
        err = pw.start("standturn")
        if err:
            self._show(err, True)
        else:
            self._show("서기·회전 시작: 서기 자세로 이동 중", False)

    # ------------------------------------------------------------------ 표시
    def _sync_buttons(self):
        pw = self.app.policy
        on = self._mine() and pw.state == "walk"
        cur = command_kind(pw.command) if on else None
        for key, b in self.cmd_btns.items():
            b.setEnabled(on)
            if b.isChecked() != (key == cur):
                self.cmd_group.setExclusive(False)
                b.setChecked(key == cur)
                self.cmd_group.setExclusive(True)

    def refresh(self):
        app, pw = self.app, self.app.policy
        st = pw.state
        mine = self._mine()
        other = pw.active and not mine
        self.start_btn.setEnabled(not pw.active)
        self.floor_btn.setEnabled(mine and st == "hold")
        self.stop_btn.setEnabled(pw.active)
        self.pd_btn.setEnabled(mine and st == "walk")
        self._sync_buttons()
        lines = []
        if other:
            lines.append(f"<span style='color:{C['warning']}'>'{KIND_KO.get(pw.kind, pw.kind)}' 탭에서 실행 중입니다 ({pw.policy_name}). "
                         "이 탭의 명령은 쓰지 않습니다.</span>")
        if mine or not pw.active:
            col = {"walk": C["real"], "hold": C["good"], "ramp": C["warning"], "starting": C["warning"],
                   "stand": C["warning"], "stopped": C["muted"], "error": C["critical"]}.get(st, C["muted"])
            shown = st if (mine or st in ("stopped", "error")) and pw.kind == "standturn" else "idle"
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
            mode = pw.mode
            mcol = C["real"] if mode == "turn" else C["good"]
            lines.append(f"지금 명령 <b>{pw.cmd_label}</b> · Radxa가 돌리는 정책 "
                         f"<span style='color:{mcol}'><b>{MODE_KO.get(mode, mode or '—')}</b></span>"
                         + (f" · 정책 {app.now() - pw.floor_t:.1f} s" if pw.floor_t else ""))
            tl = pw.turn_live()
            if tl is not None:
                dur, total, r = tl
                lines.append(f"회전 중 {dur:.1f} s · yaw {'—' if total is None else f'{total:+.0f}°'} (회전 방향 기준) · "
                             f"실측 {'재는 중' if r is None else f'{r:.2f} rad/s'} (명령 {abs(pw.command[2]):g})")
            al = pw.after_live()
            if al is not None:
                rec, dt, y = al
                b1 = "" if rec["back1"] is None else f" · 1 s {rec['back1']:+.1f}°"
                lines.append(f"{rec['label']} 멈춘 뒤 {dt:.1f} s: {'—' if y is None else f'{y:+.1f}°'}{b1} "
                             f"(6 s에 기록, − = 되돌아감; 시뮬 6 s {SIM_BACK_6S[rec['sign']][0]:+.1f}~"
                             f"{SIM_BACK_6S[rec['sign']][1]:+.1f}°)")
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
        if pw.kind == "standturn" and pw.turns:
            rows = []
            for t in pw.turns[-6:]:
                r = "?" if t["rate_meas"] is None else f"{t['rate_meas']:.2f}"
                back = (f"1 s {t['back1']:+.1f}° · 6 s {t['back6']:+.1f}°" if t.get("back6") is not None else
                        f"되돌아감 재는 중" if t is pw._after else
                        f"되돌아감 못 잼 ({t['next']}" + (f", {t['cut']:.1f} s에 끊김)" if t.get("cut") else ")"))
                rows.append(f"{t['label']}: {t['dur']:.1f} s, 실측 {r} rad/s · {back}")
            lines.append(f"<span style='color:{C['ink2']}'>회전 기록 (최근 {len(rows)}개, 시뮬 1 s ±{SIM_BACK_1S:g}° 안):<br>"
                         + "<br>".join(rows) + "</span>")
        if pw.kind == "standturn" and st in ("stopped", "error") and pw.reason:
            lines.append(f"<span style='color:{C['critical'] if st == 'error' else C['ink2']}'>"
                         f"{'멈춘 이유' if st == 'stopped' else '이유'}: {pw.reason}</span>")
        if pw.kind == "standturn" and pw.fetch_note:
            lines.append(f"<span style='color:{C['muted']}'>{pw.fetch_note}</span>")
        if not pw.active:
            probs = pw.preflight("standturn")
            notes = pw.notes("standturn")
            if probs:
                lines.append(f"<span style='color:{C['warning']}'>⚠ " + "<br>⚠ ".join(probs) + "</span>")
            else:
                lines.append(f"시작 준비 완료: Radxa 경유, 12개 관절, IMU 확인 · {SWITCH_WALK_POLICY} + {TURN_POLICY}")
            if notes:
                lines.append(f"<span style='color:{C['muted']}'>※ " + "<br>※ ".join(notes) + "</span>")
        self.status.setText("<br>".join(lines))
