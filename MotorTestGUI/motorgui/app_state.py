"""GUI와 무관한 핵심 상태: 설정, CAN 링크, 목표, 시뮬, 기록, 명령(안전 검사 포함).

명령 메서드는 실패하면 이유 문자열을, 성공하면 None을 돌려준다.
"""
import json
import math
import os
import shutil
import stat
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from datetime import datetime
from collections import deque

import mujoco
import numpy as np

from .can_link import CanLink
from .commander import Commander, move_duration
from .config import (GUI_ROOT, TEAM_CALIB_PATH, TEAM_REPO_URL, TEAM_SPAN_DEG, TEAM_ZERO_PATH, TURN_TO_JOINT_DEG,
                     ZERO_SOURCE_KO, load_team_zero, parse_team_calibration)
from .imu import roll_pitch_yaw, tilt_data, tilt_matrix
from .policy_walk import PolicyWalk
from .sim import SimRobot, joint_infos, load_model
from .walk import WalkTest
from . import protocol as P

TARGET_HIST_LEN = 4000


class App:
    def __init__(self, cfg, mjcf_path):
        self.cfg = cfg
        self._t0 = time.perf_counter()
        self.cmdr = Commander(cfg.names)
        self.link = CanLink(cfg, self.cmdr, self.now)
        self.mjcf_path = mjcf_path
        self.model, self.model_note = load_model(mjcf_path)
        self.infos = joint_infos(self.model, cfg)
        self.sim = SimRobot(self.model, self.infos)
        self.real_data = mujoco.MjData(self.model)
        self.target_data = mujoco.MjData(self.model)
        # 실물 3D 그림용: '자세 반영'이 켜져 있으면 IMU roll·pitch만큼 몸통째 기울인 사본 (계산에는 real_data를 씀)
        self.attitude_on = False
        self._real_tilt = mujoco.MjData(self.model)
        self._target_tilt = mujoco.MjData(self.model)
        self.real_view, self.target_view = self.real_data, self.target_data
        self.view_tilt = None                  # 이번 프레임에 그림에 반영한 (roll, pitch) [rad]
        self._base_body = next((b for b in range(1, self.model.nbody) if self.model.body_parentid[b] == 0), 0)
        self.sim_idle_mode = "follow"          # follow: 실물 따라가기 / passive: 힘 풀림(중력)
        self.send_real = True
        self.tgt_hist = {n: deque(maxlen=TARGET_HIST_LEN) for n in cfg.names}
        self.range_rec = {n: [math.inf, -math.inf] for n in cfg.names}
        self.logs = deque(maxlen=1000)
        self.dirty = False
        self.sweep_active = False              # 가동범위 기반 영점: 기록 중
        self.team_fetch = None                 # 팀 영점 가져오기 (백그라운드): {"state": running/done/error, "msg"}
        self.sweep_joint = None                # 그 관절 이름
        self.sweep_t0 = 0.0
        self._follow = {}
        self._sim_hold = {}
        self.walk = WalkTest(self)             # 보행 테스트 (규칙 기반)
        self.policy = PolicyWalk(self)         # 정책 보행 (Radxa에서 RL 정책)
        self.link.policy_handler = self.policy.on_message
        self.link.on_closed = self.policy.on_disconnect
        self.log(f"모델: {mjcf_path} ({self.model_note})")
        missing = [n for n, i in self.infos.items() if i is None]
        if missing:
            self.log(f"MJCF에 없는 관절: {', '.join(missing)}")

    # ------------------------------------------------------------------ 기본
    def now(self):
        return time.perf_counter() - self._t0

    def log(self, text):
        self.logs.append((self.now(), text))

    def node(self, name):
        return self.link.nodes[self.cfg.joint(name).node]

    def online(self, name):
        return self.node(name).online(self.now())

    def closed_loop(self, name):
        return self.node(name).closed_loop(self.now())

    def real_q(self, name):
        """실측 관절 각도 [rad] (연결 안 됐으면 None)."""
        j = self.cfg.joint(name)
        ns = self.link.nodes[j.node]
        if ns.pos is None or not ns.online(self.now()):
            return None
        return j.q_from_turn(ns.pos, ns.k)

    def real_qd(self, name):
        j = self.cfg.joint(name)
        ns = self.link.nodes[j.node]
        if ns.vel is None or not ns.online(self.now()):
            return None
        return j.direction * ns.vel * 2 * math.pi / 15.0

    def real_tau(self, name):
        j = self.cfg.joint(name)
        ns = self.link.nodes[j.node]
        if ns.iq is None or not ns.online(self.now()):
            return None
        return j.torque_from_iq(ns.iq)

    def status(self, name):
        """ok | uncal | offline | error | nomodel"""
        if self.infos.get(name) is None:
            return "nomodel"
        ns = self.node(name)
        if not ns.online(self.now()) or ns.pos is None:
            return "offline"
        if ns.axis_error:
            return "error"
        if not self.cfg.joint(name).calibrated:
            return "uncal"
        return "ok"

    def real_connected(self):
        return self.link.connected

    # ------------------------------------------------------------------ 매 프레임
    def update(self):
        self.walk.update()
        self.policy.tick()                      # 정책 보행 중 버스 전압 감시 (21.5 V 아래면 모두 힘 풀기)
        t = self.now()
        # 실물 자세 (연결 안 된 관절은 0)
        ptg = self.policy.target_q()            # 정책 보행 중이면 Radxa가 보낸 목표 (10 Hz)
        for name, info in self.infos.items():
            if info is None:
                continue
            q = self.real_q(name)
            self.real_data.qpos[info.qadr] = 0.0 if q is None else q
            tg = self.cmdr.target_q(name, t) if ptg is None else ptg.get(name)
            self.target_data.qpos[info.qadr] = tg if tg is not None else (0.0 if q is None else q)
            self._follow[name] = q
            if q is not None:
                r = self.range_rec[name]
                r[0], r[1] = min(r[0], q), max(r[1], q)
            self.tgt_hist[name].append((t, math.nan if tg is None else tg))
        mujoco.mj_kinematics(self.model, self.real_data)
        mujoco.mj_kinematics(self.model, self.target_data)
        self._update_view_tilt()
        self.sim.advance(t, self._sim_targets)

    def _update_view_tilt(self):
        """'자세 반영'이 켜져 있고 IMU 값이 새것이면 실물 그림(실측·목표 겹침)을 몸통 기준으로 roll·pitch만큼 돌린다."""
        self.view_tilt = None
        q = self.link.imu.fresh_q() if self.attitude_on else None
        if q is None:
            self.real_view, self.target_view = self.real_data, self.target_data
            return
        roll, pitch, _ = roll_pitch_yaw(q)
        rot = tilt_matrix(roll, pitch)
        pivot = self.real_data.xpos[self._base_body].copy()
        for src, dst in ((self.real_data, self._real_tilt), (self.target_data, self._target_tilt)):
            dst.qpos[:] = src.qpos
            mujoco.mj_kinematics(self.model, dst)
            tilt_data(self.model, dst, rot, pivot)
        self.real_view, self.target_view = self._real_tilt, self._target_tilt
        self.view_tilt = (roll, pitch)

    def imu_apply(self):
        """IMU 설정을 바꾼 뒤: Radxa에서 IMU를 그 설정으로 다시 시작 (센서 '없음'이면 끔). 실패하면 이유."""
        self.dirty = True
        return self.link.imu_apply()

    def _sim_targets(self, t):
        out = {}
        for name in self.sim.infos:
            tg = self.cmdr.target_q(name, t)
            if tg is not None:
                self._sim_hold.pop(name, None)
                out[name] = tg
            elif self.sim_idle_mode == "follow":
                q = self._follow.get(name)
                if q is not None:
                    self._sim_hold.pop(name, None)
                    out[name] = q
                else:   # 실물 값이 없으면 지금 시뮬 자세 유지
                    out[name] = self._sim_hold.setdefault(name, self.sim.q(name))
            else:
                out[name] = None
        return out

    # ------------------------------------------------------------------ 연결
    def connect(self, interface, channels, bitrate, virtual_kwargs=None):
        """channels: 포트 이름 목록 (CANable 하나면 1개, 두 개면 2개). 문제가 있으면 이유 문자열."""
        if isinstance(channels, str):
            channels = [channels]
        channels = [c for c in (channels or []) if c] or [""]
        if interface == "radxa":         # Radxa 경유: channels[0] = SSH 별칭·주소. CANable은 Radxa가 찾음
            host = channels[0].strip() or self.cfg.radxa_host or "radxa"
            self.cfg.radxa_enabled, self.cfg.radxa_host, self.cfg.can_bitrate = True, host, int(bitrate)
            self.link.start("radxa", [host], bitrate, self.cfg.poll_hz)
            return None
        if interface != "virtual":
            self.cfg.radxa_enabled = False
        if len(channels) > 2:
            return "CAN 포트는 두 개까지 씁니다"
        if len(channels) == 2 and channels[0].upper() == channels[1].upper():
            return f"포트 1과 포트 2가 같습니다 ({channels[0]}). 두 번째 CANable의 포트를 고르거나 '사용 안 함'으로 두세요"
        if interface != "virtual":   # 가상 연습은 저장할 기본 어댑터로 남기지 않음
            self.cfg.can_interface, self.cfg.can_bitrate = interface, int(bitrate)
            self.cfg.can_channel = channels[0]
            self.cfg.can_channel2 = channels[1] if len(channels) > 1 else ""
        if interface == "virtual":
            vk = dict(cfg=self.cfg, mjcf_path=str(self.mjcf_path))
            vk.update(virtual_kwargs or {})
            virtual_kwargs = vk
        self.link.start(interface, channels, bitrate, self.cfg.poll_hz, virtual_kwargs)
        return None

    def disconnect(self):
        if self.walk.active:
            self.walk.abort("연결 끊기")
        if self.sweep_active:
            self.sweep_cancel()
        if self.link.connected and self.any_real_enabled():
            self.idle_all()
            time.sleep(0.05)
        self.link.stop()
        for n in self.cfg.names:
            tg = self.cmdr.get(n)
            if tg is not None and tg.real:
                self.cmdr.clear(n)

    def any_real_enabled(self):
        return any(self.closed_loop(n) for n in self.cfg.names)

    # ------------------------------------------------------------------ 명령
    def _use_real(self, name):
        return self.send_real and self.link.connected

    def _walk_busy(self):
        """보행 테스트·정책 보행 중이면 다른 명령을 막는 이유 문자열."""
        if self.walk.active:
            return "보행 테스트 중입니다 ('보행 테스트' 탭의 '천천히 멈추기' 또는 Esc 모두 힘 풀기 후에)"
        if self.policy.active:
            return "정책 보행 중입니다 ('정책 보행' 탭의 멈춤 또는 Esc)"
        return None

    def enable(self, name):
        busy = self._walk_busy()
        if busy:
            return busy
        j = self.cfg.joint(name)
        t = self.now()
        if self._use_real(name):
            ns = self.link.nodes[j.node]
            if not ns.online(t) or ns.pos is None:
                return f"{j.short}: node {j.node} 응답 없음 (연결 상태 확인)"
            if self.sweep_active and name == self.sweep_joint:
                return f"{j.short}의 가동범위를 기록하는 중이라 토크를 켜지 않습니다 (먼저 '끝' 또는 '취소')"
            self.link.send_enable(j.node)
            self.cmdr.hold(name, j.q_from_turn(ns.pos, ns.k), t, real=True)
            self.log(f"{j.short}: 토크 켜기 (node {j.node}, 지금 위치 유지)")
        else:
            q = self.sim.q(name)
            if q is None:
                return f"{j.short}: 시뮬 모델에 없는 관절"
            self.cmdr.hold(name, q, t, real=False)
            self.log(f"{j.short}: 시뮬에서만 위치 유지 (실물 {'연결 안 됨' if self.send_real else '보내기 꺼짐'})")
        return None

    def disable(self, name):
        j = self.cfg.joint(name)
        if self.link.connected:      # 힘 풀기는 '실물에 보내기'와 상관없이 항상 보낸다
            self.link.send_disable(j.node)
        self.cmdr.clear(name)
        self.log(f"{j.short}: 힘 풀기")
        return None

    def clear_errors(self, name):
        j = self.cfg.joint(name)
        if not self.link.connected:
            return "실물이 연결되지 않았습니다"
        self.link.send_clear_errors(j.node)
        self.log(f"{j.short}: 에러 지우기 요청")
        return None

    def idle_all(self, reason="모두 힘 풀기 (Esc / 빨간 버튼)"):
        """모든 노드 IDLE + 모든 목표 지움. 보행 테스트·정책 보행 중이면 바로 끝난다.

        정책 보행: 멈춤 명령을 먼저 보내고 IDLE을 보낸다. Radxa 중계는 GUI의 IDLE 프레임만 봐도 정책을 멈춘다."""
        self.policy.on_idle_all(reason)
        if self.link.connected:
            self.link.send_idle_all()
        self.walk.on_idle_all(reason)
        self.cmdr.clear_all()
        self.log(f"모두 힘 풀기 ({reason})" if not reason.startswith("모두 힘 풀기") else reason)

    def _check_move(self, name, q_to):
        """(q_to_clamped, 오류 메시지, 안내 메시지)"""
        busy = self._walk_busy()
        if busy:
            return None, busy, None
        j = self.cfg.joint(name)
        info = self.infos.get(name)
        tg = self.cmdr.get(name)
        if tg is None:
            if self._use_real(name):
                return None, f"{j.short}: 먼저 '토크 켜기'를 누르세요", None
            err = self.enable(name)   # 시뮬 전용이면 자동으로 유지 시작
            if err:
                return None, err, None
            tg = self.cmdr.get(name)
        if tg.real and not self.closed_loop(name):
            return None, f"{j.short}: 실물 축이 아직 위치 제어 상태가 아닙니다 ({P.state_text(self.node(name).state)})", None
        note = None
        if info is not None and (j.calibrated or not tg.real):
            qc = info.clamp(q_to, math.radians(self.cfg.limit_margin_deg))
            if abs(qc - q_to) > 1e-6:
                note = (f"{j.short}: 목표 {math.degrees(q_to):+.1f}° -> 시뮬 관절 범위(여유 "
                        f"{self.cfg.limit_margin_deg:g}°) 안의 {math.degrees(qc):+.1f}°로 줄임")
                q_to = qc
        step = abs(q_to - tg.eval(self.now()))
        if math.degrees(step) > self.cfg.max_step_deg + 1e-6:
            return None, (f"{j.short}: 한 번에 {math.degrees(step):.1f}° 이동은 최대 {self.cfg.max_step_deg:g}°를 넘습니다 "
                          f"(나눠서 움직이거나 '한 번 최대'를 늘리세요)"), None
        return q_to, None, note

    def move_rel(self, name, d_deg):
        tg = self.cmdr.get(name)
        base = tg.q1 if tg is not None else (self.real_q(name) if self._use_real(name) else self.sim.q(name))
        if base is None:
            return f"{self.cfg.joint(name).short}: 지금 각도를 모릅니다"
        return self._move(name, base + math.radians(d_deg), f"상대 {d_deg:+g}°")

    def move_abs(self, name, deg):
        j = self.cfg.joint(name)
        if self._use_real(name) and not j.calibrated:
            return f"{j.short}: 영점이 없어 절대 각도 명령을 쓸 수 없습니다 ('영점·방향' 탭에서 먼저 영점 설정)"
        return self._move(name, math.radians(deg), f"절대 {deg:+g}°")

    def _move(self, name, q_to, what):
        q_to, err, note = self._check_move(name, q_to)
        if err:
            return err
        if note:
            self.log(note)
        tg = self.cmdr.move(name, q_to, self.now(), math.radians(self.cfg.max_speed_dps))
        j = self.cfg.joint(name)
        self.log(f"{j.short}: {what} -> 목표 {math.degrees(q_to):+.2f}° ({tg.T:.2f} s"
                 f"{'' if tg.real else ', 시뮬만'})")
        return None

    # ------------------------------------------------------------------ 모든 관절
    def enable_all(self):
        """연결된 모든 관절 토크 켜기 (관절마다 지금 위치 유지, '토크 켜기'와 같음).

        돌려줌: (켠 관절 짧은 이름 목록, 이미 켜진 관절 목록, [(관절, 이유)] 못 켠 관절)."""
        busy = self._walk_busy()
        if busy:
            return [], [], [("전체", busy)]
        done, already, skipped = [], [], []
        for name in self.cfg.names:
            j = self.cfg.joint(name)
            tg = self.cmdr.get(name)
            if tg is not None and tg.real == self._use_real(name):
                already.append(j.short)
                continue
            err = self.enable(name)
            if err:
                skipped.append((j.short, err))
            else:
                done.append(j.short)
        self.log(f"모든 관절 힘 주기: 켬 {len(done)}개" + (f", 이미 켜짐 {len(already)}개" if already else "")
                 + (f", 못 켬 {len(skipped)}개 ({', '.join(s for s, _ in skipped)})" if skipped else ""))
        return done, already, skipped

    def plan_zero_all(self):
        """'모든 관절 0°로 이동' 계획. 토크가 켜진(목표가 있는) 관절만, 영점이 있는 관절만 움직인다.

        돌려줌: (계획 [{name, short, q_now, q_to, dist} (deg)], [(관절, 이유)] 건너뛸 관절, 걸리는 시간 s).
        목표 0°는 '범위 여유' 때문에 범위 끝이 0°인 관절(무릎)에서는 ∓여유°가 된다 (관절별 '0°로'와 같음)."""
        t = self.now()
        plan, skipped = [], []
        margin = math.radians(self.cfg.limit_margin_deg)
        for name in self.cfg.names:
            j = self.cfg.joint(name)
            tg = self.cmdr.get(name)
            if tg is None:
                if self.online(name) or not self._use_real(name):
                    skipped.append((j.short, "토크 꺼짐"))
                continue
            if tg.real and not self.closed_loop(name):
                skipped.append((j.short, f"아직 위치 제어가 아님 ({P.state_text(self.node(name).state)})"))
                continue
            if tg.real and not j.calibrated:
                skipped.append((j.short, "영점 없음"))
                continue
            info = self.infos.get(name)
            q_to = 0.0 if info is None or not (j.calibrated or not tg.real) else info.clamp(0.0, margin)
            q_now = tg.eval(t)
            plan.append({"name": name, "short": j.short, "q_now": math.degrees(q_now), "q_to": math.degrees(q_to),
                         "dist": abs(math.degrees(q_to - q_now))})
        dmax = max((p["dist"] for p in plan), default=0.0)
        T = move_duration(math.radians(dmax), math.radians(self.cfg.max_speed_dps))
        return plan, skipped, T

    def move_all_zero(self):
        """토크가 켜진 모든 관절을 0°로 같이 출발·같이 도착시킨다 (가장 많이 움직이는 관절의 최고 속도 = 이동 설정의
        속도). '한 번 최대' 제한은 적용하지 않는다 (화면에서 거리를 보여 주고 확인을 받음). 보호 정지는 그대로."""
        busy = self._walk_busy()
        if busy:
            return busy
        plan, skipped, T = self.plan_zero_all()
        if not plan:
            why = {}
            for _, r in skipped:
                why[r] = why.get(r, 0) + 1
            return "0°로 움직일 관절이 없습니다 (먼저 '모든 관절 힘 주기')" + \
                (": " + ", ".join(f"{r} {c}개" for r, c in why.items()) if why else "")
        t = self.now()
        for p in plan:
            self.cmdr.move_timed(p["name"], math.radians(p["q_to"]), t, T)
        far = max(plan, key=lambda p: p["dist"])
        self.log(f"모든 관절 0°로 이동: {len(plan)}개, {T:.1f} s (가장 많이 {far['short']} {far['dist']:.1f}°)"
                 + (f", 건너뜀 {', '.join(s for s, _ in skipped)}" if skipped else ""))
        return None

    # ------------------------------------------------------------------ 영점·방향
    def set_angle_here(self, name, deg):
        """지금 실측 위치를 관절 각도 deg로 정의 (zero_turn 계산)."""
        busy = self._walk_busy()
        if busy:
            return busy
        j = self.cfg.joint(name)
        ns = self.link.nodes[j.node]
        if ns.pos is None or not ns.online(self.now()):
            return f"{j.short}: 실측 위치가 없습니다 (연결 확인)"
        if self.cmdr.get(name) is not None and self.cmdr.get(name).real:
            return f"{j.short}: 토크가 켜진 동안에는 영점을 바꾸지 않습니다 (먼저 '힘 풀기')"
        if self.cfg.zero_source != "pc":
            return self.TEAM_ZERO_LOCKED
        j.zero_turn = j.zero_turn_pc = ns.pos + ns.k - j.direction * deg / TURN_TO_JOINT_DEG
        self.range_rec[name] = [math.inf, -math.inf]
        self.dirty = True
        self.log(f"{j.short}: 지금 자세 = {deg:+.2f}°로 영점 설정 (zero_turn {j.zero_turn:.5f})")
        return None

    def zero_all_here(self):
        done, skipped = [], []
        for j in self.cfg.joints:
            err = self.set_angle_here(j.name, 0.0) if self.online(j.name) else "offline"
            (skipped if err else done).append(j.short)
        return done, skipped

    def set_direction(self, name, d):
        j = self.cfg.joint(name)
        d = -1 if d < 0 else 1
        if d == j.direction:
            return None
        busy = self._walk_busy()
        if busy:
            return busy
        if self.cmdr.get(name) is not None and self.cmdr.get(name).real:
            return f"{j.short}: 토크가 켜진 동안에는 방향을 바꾸지 않습니다 (먼저 '힘 풀기')"
        j.direction = d
        j.dir_checked = None          # 방향을 바꿨으니 실물로 다시 확인해야 함
        self.range_rec[name] = [math.inf, -math.inf]
        self.dirty = True
        self.log(f"{j.short}: 방향 {d:+d}. 영점을 0° 자세에서 잡았다면 그대로 맞고, 다른 각도에서 잡았다면 다시 잡으세요. "
                 "+5° 시험으로 확인한 뒤 '실물로 확인함'을 체크하세요")
        return None

    def set_dir_checked(self, name, on):
        """실물 +5° 시험으로 방향이 시뮬과 같은 것을 확인했다는 표시 (설정 파일에 날짜로 저장)."""
        j = self.cfg.joint(name)
        new = time.strftime("%Y-%m-%d") if on else None
        if (j.dir_checked is not None) == bool(on):
            return None
        j.dir_checked = new
        self.dirty = True
        self.log(f"{j.short}: 방향 {j.direction:+d} " + ("실물로 확인함" if on else "확인 표시 지움"))
        return None

    def check_all_dirs(self):
        today = time.strftime("%Y-%m-%d")
        n = 0
        for j in self.cfg.joints:
            if j.dir_checked is None:
                j.dir_checked = today
                n += 1
        if n:
            self.dirty = True
        self.log(f"모든 관절 방향 실물로 확인함 표시 ({n}개 새로)")
        return n

    def set_torque_sign(self, name, s):
        j = self.cfg.joint(name)
        j.torque_sign = -1 if s < 0 else 1
        j.torque_sign_src = "GUI에서 바꿈"
        self.dirty = True

    def set_boot_ref(self, name, deg):
        j = self.cfg.joint(name)
        j.boot_ref_deg = float(deg)
        self.dirty = True

    def clear_zero(self, name):
        busy = self._walk_busy()
        if busy:
            return busy
        j = self.cfg.joint(name)
        if self.cmdr.get(name) is not None and self.cmdr.get(name).real:
            return f"{j.short}: 토크가 켜진 동안에는 영점을 지우지 않습니다"
        if self.cfg.zero_source != "pc":
            return self.TEAM_ZERO_LOCKED
        j.zero_turn = j.zero_turn_pc = None
        self.link.nodes[j.node].k = 0
        self.range_rec[name] = [math.inf, -math.inf]
        self.dirty = True
        self.log(f"{j.short}: 영점 지움 (미보정)")
        return None

    def rewrap(self, names=None):
        """지금 자세가 boot_ref_deg +-12도 안이라고 보고 정수 turn을 다시 고름."""
        out = []
        for name in names or self.cfg.names:
            j = self.cfg.joint(name)
            ns = self.link.nodes[j.node]
            if ns.pos is None or (self.cmdr.get(name) is not None and self.cmdr.get(name).real):
                continue
            k = j.unwrap_k(ns.pos)
            if k != ns.k:
                out.append(f"{j.short} {ns.k:+d}->{k:+d} turn")
            ns.k = k
        self.log("각도 다시 맞춤: " + (", ".join(out) if out else "바뀐 관절 없음"))

    def reset_range_rec(self):
        for n in self.range_rec:
            self.range_rec[n] = [math.inf, -math.inf]

    # ------------------------------------------------------------------ 영점 세트 (이 PC / 가동범위 기반 팀)
    TEAM_ZERO_LOCKED = ("영점은 가동범위 기반 팀 영점을 씁니다 (2026-12-09부터 이 PC 영점은 고르지 않음). "
                        "영점을 바꾸려면 '영점·방향 설정' 탭 맨 위에서 팀 파일을 다시 가져오세요")

    def set_zero_source(self, src):
        """지금 쓰는 영점 세트를 바꾼다. 2026-12-09부터 "team"만 (팀 파일이 없어서 "pc"로 읽던 것을 팀으로).
        토크가 켜진 관절이 있으면 거부 (영점이 바뀌면 관절이 움직임)."""
        if src not in ZERO_SOURCE_KO:
            return f"모르는 영점 세트: {src}"
        if src == "pc" and src != self.cfg.zero_source:
            return "이 PC 영점은 2026-12-09부터 쓰지 않습니다 (가동범위 기반 팀 영점만)"
        if src == self.cfg.zero_source:
            return None
        busy = self._walk_busy()
        if busy:
            return busy
        if self.sweep_active:
            return "가동범위 기록 중에는 영점 세트를 바꾸지 않습니다 ('끝' 또는 '취소' 뒤에)"
        on = [self.cfg.joint(n).short for n in self.cfg.names
              if self.closed_loop(n) or (self.cmdr.get(n) is not None and self.cmdr.get(n).real)]
        if on:
            return ("토크가 켜진 관절이 있습니다 (" + ", ".join(on) + "). 영점이 바뀌면 같은 목표에서 관절이 움직이니 "
                    "먼저 모두 힘을 푸세요")
        if src == "team" and not (self.cfg.team_zero or {}).get("joints"):
            return "팀 영점을 아직 가져오지 않았습니다 ('팀 레포에서 가져오기')"
        missing = self.cfg.apply_zero_source(src)
        self.cmdr.clear_all()                  # 시뮬 전용 목표도 새 영점 기준으로 다시 잡게
        self.reset_range_rec()
        self.dirty = True
        rows = self.zero_set_rows()
        big = max((r for r in rows if r["diff"] is not None), key=lambda r: abs(r["diff"]), default=None)
        self.log(f"영점 세트 → {self.zero_source_label()}"
                 + (f" (이 PC 영점과 최대 {abs(big['diff']):.1f}° 차이, {big['short']})" if big else "")
                 + (f"; 팀 값이 없어 이 PC 영점 그대로: {', '.join(missing)}" if missing and src == "team" else ""))
        return None

    def zero_source_label(self, src=None):
        src = src or self.cfg.zero_source
        return self.cfg.team_zero_label() if src == "team" else ZERO_SOURCE_KO["pc"]

    def zero_set_rows(self):
        """관절별 비교: [{name, short, pc, team, diff}] (diff = 같은 자세에서 팀 영점으로 읽은 각도 − 이 PC 영점 [deg])."""
        out = []
        for j in self.cfg.joints:
            out.append({"name": j.name, "short": j.short, "pc": j.zero_turn_pc, "team": self.cfg.team_zero_turn(j),
                        "diff": self.cfg.zero_set_diff_deg(j)})
        return out

    def import_team_zero(self, data, src):
        """팀 calibration.json 내용을 config/team_zero.json으로 저장하고 쓰게 한다. src: 출처 정보 dict.
        팀 영점을 쓰는 중이면 새 값을 바로 적용 (토크가 켜져 있으면 다음에 세트를 바꿀 때 적용). 돌려줌: (오류, 안내)."""
        joints, probs = parse_team_calibration(data, self.cfg.names)
        if not joints:
            return "팀 영점 파일에 쓸 수 있는 관절이 없습니다" + (f" ({'; '.join(probs)})" if probs else ""), None
        info = dict(src)
        info.update({"imported_at": datetime.now().isoformat(timespec="seconds"), "joints": joints, "problems": probs,
                     "note": "enc_ref = 관절 0° 자세의 엔코더 위치 소수부 [motor turn] (팀 auto_zero.py, 기구 끝 기준)"})
        path = self.cfg.path.parent / TEAM_ZERO_PATH.name
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")
        except OSError as e:
            return f"팀 영점을 저장하지 못했습니다: {e}", None
        old = self.cfg.team_zero
        self.cfg.team_zero = load_team_zero(path)
        note = f"팀 영점 {len(joints)}개 관절 가져옴 ({self.cfg.team_zero_label()})"
        if probs:
            note += " · 뺀 관절: " + "; ".join(probs)
        # 2026-12-09: 팀 영점 하나만 씀 → 가져오면 늘 바로 적용 (팀 파일이 없어 이 PC 영점으로 읽던 때도)
        on = [n for n in self.cfg.names if self.closed_loop(n) or
              (self.cmdr.get(n) is not None and self.cmdr.get(n).real)]
        if on or self.policy.active or self.sweep_active:
            self.cfg.team_zero = old
            return "토크가 켜져 있거나 정책·가동범위 기록 중이라 새 팀 영점을 적용하지 않았습니다 (모두 힘 푼 뒤 다시)", None
        was = self.cfg.zero_source
        self.cfg.apply_zero_source("team")
        self.cmdr.clear_all()
        self.reset_range_rec()
        if was != "team":
            self.dirty = True
        note += " · 새 값을 바로 적용함"
        self.log(note)
        return None, note

    def import_team_zero_file(self, path):
        """내 컴퓨터의 팀 calibration.json 파일에서."""
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            return f"파일을 읽지 못했습니다: {e}", None
        return self.import_team_zero(data, {"source": "파일", "path": str(path), "file_commit": "",
                                            "file_date": datetime.fromtimestamp(Path(path).stat().st_mtime)
                                            .strftime("%Y-%m-%d")})

    def start_fetch_team_zero(self):
        """팀 레포(비공개, git 자격 증명 필요)의 main에서 legs/calibration.json을 받아 온다 (백그라운드, 수 초).
        끝나면 self.team_fetch["state"]가 done/error. GUI는 그동안 계속 돈다 (Radxa 감시가 끊기지 않게)."""
        if self.team_fetch and self.team_fetch.get("state") == "running":
            return "이미 가져오는 중입니다"
        self.team_fetch = {"state": "running", "msg": "팀 레포에서 받는 중…"}
        threading.Thread(target=self._fetch_team_zero, daemon=True, name="team-zero").start()
        return None

    def _fetch_team_zero(self):
        tmp = tempfile.mkdtemp(prefix="team_zero_")
        env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
        kw = dict(capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=90,
                  creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            r = subprocess.run(["git", "-c", "core.longpaths=true", "clone", "--depth", "1", "--filter=blob:none",
                                "--no-checkout", TEAM_REPO_URL, tmp], **kw)
            if r.returncode != 0:
                raise RuntimeError("git clone 실패: " + (r.stderr or "").strip().splitlines()[-1:][0]
                                   if (r.stderr or "").strip() else f"git clone 실패 ({r.returncode})")
            show = subprocess.run(["git", "-C", tmp, "show", f"HEAD:{TEAM_CALIB_PATH}"], **kw)
            if show.returncode != 0:
                raise RuntimeError(f"팀 레포에 {TEAM_CALIB_PATH}가 없습니다")
            head = subprocess.run(["git", "-C", tmp, "log", "-1", "--format=%h|%cs|%s"], **kw).stdout.strip()
            h, date, subj = (head.split("|", 2) + ["", "", ""])[:3]
            data = json.loads(show.stdout)
            err, note = self.import_team_zero(data, {"source": TEAM_REPO_URL, "path": TEAM_CALIB_PATH,
                                                     "file_commit": h, "file_date": date, "head_subject": subj})
            self.team_fetch = {"state": "error" if err else "done", "msg": err or note}
        except FileNotFoundError:
            self.team_fetch = {"state": "error", "msg": "git이 없습니다 ('파일에서' 버튼으로 팀 calibration.json을 고르세요)"}
        except (RuntimeError, ValueError, subprocess.TimeoutExpired) as e:
            self.team_fetch = {"state": "error", "msg": f"팀 영점을 받지 못했습니다: {e}"}
        finally:
            shutil.rmtree(tmp, onerror=lambda f, pth, _e: (os.chmod(pth, stat.S_IWRITE), f(pth)))

    # ------------------------------------------------------------------ 가동범위 기반 영점 (관절 하나씩)
    # '가동범위 기반 영점 세팅 시작' -> 그 관절의 힘을 푼 채 손으로 양쪽 기구 끝까지 훑음 -> '끝 → 영점 계산·적용'.
    # 엔코더 최소/최대(모터 turn)를 기구 끝 각도(JointCfg.stop_lo_deg / stop_hi_deg, 기본 = MJCF 한계)로 보고,
    # 두 끝에서 구한 영점의 평균을 쓴다. 실제 폭이 모델보다 넓으면(팀 실측 +0.7~+4.8°) 양쪽으로 넘어간 양이 상쇄되어,
    # 한쪽 끝만 쓰는 것(팀 auto_zero)보다 오차가 작다 (남는 오차 = 두 끝에서 넘어간 양 차이의 절반).
    # 폭이 모델 폭 −3°~+6° 안이면 바로 적용, 더 좁으면 적용하지 않음(끝까지 못 감), 더 넓으면 사람이 확인한 뒤에만 적용.
    SWEEP_NARROW_DEG = 3.0
    SWEEP_WIDE_DEG = 6.0
    SWEEP_LOG = GUI_ROOT / "logs" / "zero_sweep.csv"

    def sweep_start(self, name):
        busy = self._walk_busy()
        if busy:
            return busy
        if not self.link.connected:
            return "실물 로봇에 연결되어 있지 않습니다"
        if self.sweep_active:
            return f"이미 {self.cfg.joint(self.sweep_joint).short} 가동범위를 기록하는 중입니다 ('끝' 또는 '취소')"
        j = self.cfg.joint(name)
        ns = self.node(name)
        if not ns.online(self.now()) or ns.pos is None:
            return f"{j.short}가 응답하지 않습니다"
        tg = self.cmdr.get(name)
        if self.closed_loop(name) or (tg is not None and tg.real):
            return f"{j.short}의 토크가 켜져 있습니다. 먼저 이 관절의 힘을 푸세요 ('명령' 탭의 '힘 풀기')"
        if self.cfg.zero_source != "pc":
            return self.TEAM_ZERO_LOCKED
        if not j.dir_checked:
            return (f"{j.short}의 방향을 먼저 실물로 확인하세요 (토크 켜기 → +5° → '실물로 확인함'). "
                    "방향이 틀리면 폭은 맞아도 영점이 틀립니다")
        if j.stop_lo_deg is None and j.stop_hi_deg is None:
            return f"{j.short}에 기구 끝 각도가 없습니다 (config/robot_config.json의 stop_lo_deg / stop_hi_deg)"
        self.link.start_record()
        self.sweep_active = True
        self.sweep_joint = name
        self.sweep_t0 = self.now()
        self.log(f"{j.short}: 가동범위 기반 영점 시작. 힘을 푼 채 손으로 양쪽 기구 끝까지 천천히 훑으세요")
        return None

    def sweep_cancel(self):
        self.link.stop_record()
        self.sweep_active = False
        name, self.sweep_joint = self.sweep_joint, None
        self.log(f"{'' if name is None else self.cfg.joint(name).short + ': '}가동범위 기록 취소 (영점 그대로)")

    def sweep_span(self, name):
        """이 관절의 기록 폭 [deg] (기록 없으면 None)."""
        ns = self.node(name)
        if ns.rec_n == 0 or not math.isfinite(ns.rec_pmin):
            return None
        return (ns.rec_pmax - ns.rec_pmin) * TURN_TO_JOINT_DEG

    def sweep_progress(self):
        """기록 중 화면 표시용: 관절, 경과 s, 기록 폭, 모델 폭, 지금 영점으로 본 기록 범위 [deg] (없으면 None)."""
        if not self.sweep_active or self.sweep_joint is None:
            return None
        name = self.sweep_joint
        j, ns = self.cfg.joint(name), self.node(name)
        lo, hi = j.stop_lo_deg, j.stop_hi_deg
        out = {"name": name, "short": j.short, "elapsed": self.now() - self.sweep_t0, "span": self.sweep_span(name),
               "model_span": None if lo is None or hi is None else hi - lo, "stop_lo": lo, "stop_hi": hi,
               "team_span": TEAM_SPAN_DEG.get(name), "q_range": None}
        if out["span"] is not None and j.zero_turn is not None:
            qa = j.direction * (ns.rec_pmin + ns.k - j.zero_turn) * TURN_TO_JOINT_DEG
            qb = j.direction * (ns.rec_pmax + ns.k - j.zero_turn) * TURN_TO_JOINT_DEG
            out["q_range"] = (min(qa, qb), max(qa, qb))
        return out

    def sweep_finish(self):
        """기록을 멈추고 영점을 계산한다. 폭이 맞으면(status ok) 바로 적용. 결과 dict (applied: 적용했는지)."""
        self.link.stop_record()
        self.sweep_active = False
        name, self.sweep_joint = self.sweep_joint, None
        if name is None:
            return None
        j = self.cfg.joint(name)
        r = self._sweep_result(j)
        r["applied"] = False
        if r["status"] == "ok":
            self._apply_sweep_zero(r)
        else:
            self.log(f"{j.short}: 가동범위 기록 끝 ({self.now() - self.sweep_t0:.0f} s) → 적용 안 함: {r['msg']}")
        self._log_sweep(r)
        return r

    def sweep_apply_anyway(self, r):
        """폭이 모델보다 넓거나 한쪽 끝만 있는 결과를 사람이 확인하고 적용할 때."""
        if not r.get("cands") or r.get("applied"):
            return "적용할 영점이 없습니다"
        tg = self.cmdr.get(r["name"])
        if self.closed_loop(r["name"]) or (tg is not None and tg.real):
            return f"{r['short']}의 토크가 켜져 있어 영점을 바꾸지 않았습니다"
        self._apply_sweep_zero(r)
        self._log_sweep(r)
        return None

    def _apply_sweep_zero(self, r):
        j = self.cfg.joint(r["name"])
        if self.cfg.zero_source != "pc":           # 기록을 시작한 뒤 세트를 바꿨을 때
            self.log(f"{j.short}: {self.TEAM_ZERO_LOCKED}")
            return
        j.zero_turn = j.zero_turn_pc = float(r["cands"][r["basis"]])
        self.range_rec[r["name"]] = [math.inf, -math.inf]
        self.dirty = True
        r["applied"] = True
        sh = r["shift"].get(r["basis"])
        self.log(f"{j.short}: 가동범위 기반 영점 적용 (폭 {r['span']:.1f}°"
                 + (f" / 모델 {r['model_span']:.1f}°" if r["model_span"] is not None else "")
                 + (f", 각도 읽음 {sh:+.2f}° 바뀜" if sh is not None else "") + f", zero_turn {j.zero_turn:.5f})")

    def _sweep_result(self, j):
        """한 관절의 기록 결과와 영점 후보.

        cands: {"lo"|"hi"|"avg": zero_turn}, basis: 쓸 후보, status: ok / narrow / wide / one / still / none / bad /
        nostop, q_now: 후보 영점으로 본 지금 각도 [deg], shift: 지금 영점 대비 각도 읽음이 바뀌는 양 [deg].
        """
        ns = self.link.nodes[j.node]
        lo, hi = j.stop_lo_deg, j.stop_hi_deg
        r = {"name": j.name, "short": j.short, "node": j.node, "stop_lo": lo, "stop_hi": hi,
             "span": self.sweep_span(j.name), "model_span": None if lo is None or hi is None else hi - lo,
             "team_span": TEAM_SPAN_DEG.get(j.name), "zero_old": j.zero_turn,
             "cands": {}, "basis": None, "status": "none", "msg": "", "q_now": {}, "shift": {}}
        if r["span"] is None or ns.rec_n < 5:
            r["msg"] = "기록 없음 (응답 없는 관절)"
            return r
        if ns.session != self.link.rec_session.get(j.node, ns.session):
            r["status"], r["msg"] = "bad", "기록 중에 드라이버가 끊겼다 다시 연결됨 (재부팅이면 값이 바뀜) → 다시 기록"
            return r
        if lo is None and hi is None:
            r["status"], r["msg"] = "nostop", "기구 끝 각도 없음"
            return r
        if r["span"] < 5.0:
            r["status"], r["msg"] = "still", "거의 안 움직임 → 다시 시작해서 양쪽 끝까지 훑으세요"
            return r
        d, k = j.direction, ns.k
        p_hi = (ns.rec_pmax if d > 0 else ns.rec_pmin) + k      # 관절 각도가 가장 컸을 때의 모터 위치
        p_lo = (ns.rec_pmin if d > 0 else ns.rec_pmax) + k
        if lo is not None:
            r["cands"]["lo"] = p_lo - d * lo / TURN_TO_JOINT_DEG
        if hi is not None:
            r["cands"]["hi"] = p_hi - d * hi / TURN_TO_JOINT_DEG
        if lo is not None and hi is not None:
            r["cands"]["avg"] = 0.5 * (r["cands"]["lo"] + r["cands"]["hi"])
            r["basis"] = "avg"
            diff = r["span"] - r["model_span"]
            if -self.SWEEP_NARROW_DEG <= diff <= self.SWEEP_WIDE_DEG:
                r["status"], r["msg"] = "ok", f"폭이 모델과 맞음 ({diff:+.1f}°)"
            elif diff < 0:
                r["status"] = "narrow"
                r["msg"] = (f"모델 폭보다 {-diff:.1f}° 좁음 → 한쪽 끝까지 못 간 것 같습니다. "
                            "다시 시작해서 양쪽 끝에 닿을 때까지 훑으세요")
            else:
                r["status"] = "wide"
                r["msg"] = (f"모델 폭보다 {diff:.1f}° 넓음 → 끝을 세게 눌렀거나, 다른 관절이 같이 움직였거나, "
                            "기구 끝이 모델과 다를 수 있음")
        else:
            end = lo if lo is not None else hi
            r["basis"] = "lo" if lo is not None else "hi"
            r["status"], r["msg"] = "one", f"한쪽 끝({end:+.2f}°)만 있어 폭으로 확인할 수 없음"
        p_now = (ns.pos if ns.pos is not None else ns.rec_pmax) + k
        for key, z in r["cands"].items():
            r["q_now"][key] = d * (p_now - z) * TURN_TO_JOINT_DEG
            if j.zero_turn is not None:
                r["shift"][key] = d * (j.zero_turn - z) * TURN_TO_JOINT_DEG
        return r

    def _log_sweep(self, r):
        """logs/zero_sweep.csv에 한 줄 (가동범위 기반 영점을 언제 어떻게 잡았는지 남김)."""
        try:
            self.SWEEP_LOG.parent.mkdir(parents=True, exist_ok=True)
            new = not self.SWEEP_LOG.exists()
            b = r.get("basis")
            f = lambda x, n=3: "" if x is None else f"{x:.{n}f}"
            with open(self.SWEEP_LOG, "a", encoding="utf-8", newline="") as fh:
                if new:
                    fh.write("time,joint,node,status,applied,span_deg,model_span_deg,team_span_deg,stop_lo_deg,stop_hi_deg,"
                             "zero_old_turn,zero_new_turn,shift_deg,q_now_deg\n")
                fh.write(",".join([datetime.now().isoformat(timespec="seconds"), r["name"], str(r["node"]), r["status"],
                                   str(bool(r.get("applied"))), f(r["span"], 2), f(r["model_span"], 2),
                                   f(r["team_span"], 1), f(r["stop_lo"], 2), f(r["stop_hi"], 2), f(r["zero_old"], 5),
                                   f(r["cands"].get(b) if b else None, 5), f(r["shift"].get(b) if b else None, 2),
                                   f(r["q_now"].get(b) if b else None, 2)]) + "\n")
        except OSError as e:
            self.log(f"zero_sweep.csv에 쓰지 못함: {e}")

    # ------------------------------------------------------------------ 시뮬
    def sync_sim_to_real(self):
        if self._walk_busy():
            self.log("보행 테스트 중이라 시뮬 자세를 옮기지 않음")
            return
        pose = {n: self.real_q(n) for n in self.cfg.names}
        n_ok = sum(q is not None for q in pose.values())
        self.sim.set_pose(pose)
        t = self.now()
        for n in self.cfg.names:
            tg = self.cmdr.get(n)
            if tg is not None and not tg.real and pose.get(n) is not None:
                self.cmdr.hold(n, pose[n], t, real=False)
        self.log(f"시뮬 자세를 실물에 맞춤 ({n_ok}개 관절)")

    def reset_sim(self):
        if self._walk_busy():
            self.log("보행 테스트 중이라 시뮬을 초기화하지 않음")
            return
        for n in self.cfg.names:
            tg = self.cmdr.get(n)
            if tg is not None and not tg.real:
                self.cmdr.clear(n)
        self._sim_hold.clear()
        self.sim.reset()
        self.log("시뮬을 0 자세로 초기화")

    # ------------------------------------------------------------------ 기록 (플롯용)
    def series(self, name, window):
        """선택 관절의 최근 window초 기록 -> dict of numpy (x는 '지금부터 몇 초 전', 음수)."""
        t = self.now()
        j = self.cfg.joint(name)
        ns = self.link.nodes[j.node]
        out = {}
        enc = [r for r in list(ns.enc_hist) if r[0] >= t - window]
        if enc:
            a = np.asarray(enc)
            out["real"] = (a[:, 0] - t, np.degrees(j.direction * (a[:, 1] + ns.k - (j.zero_turn or 0.0))
                                                   * 2 * np.pi / 15.0),
                           np.degrees(j.direction * a[:, 2] * 2 * np.pi / 15.0))
        iq = [r for r in list(ns.iq_hist) if r[0] >= t - window]
        if iq:
            a = np.asarray(iq)
            out["real_tau"] = (a[:, 0] - t, j.direction * j.torque_sign * a[:, 2] * j.kt * 15.0)
            out["iq"] = (a[:, 0] - t, a[:, 2])
        tg = [r for r in list(self.tgt_hist[name]) if r[0] >= t - window]
        if tg:
            a = np.asarray(tg)
            out["target"] = (a[:, 0] - t, np.degrees(a[:, 1]))
        if name in self.sim.hist:
            sh = [r for r in list(self.sim.hist[name]) if r[0] >= t - window]
            if sh:
                a = np.asarray(sh)
                out["sim"] = (a[:, 0] - t, np.degrees(a[:, 1]), np.degrees(a[:, 2]), a[:, 3])
        return out
