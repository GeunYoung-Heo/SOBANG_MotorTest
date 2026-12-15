# 정책 보행 기록 분석: policy_walk_20261215_164209_real_clamp12_viblift+stopturn6_12Nm

## 한눈에

- ⚠ 드라이버 문제로 멈춤: driver errors ['leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음']
- ⚠ 엔코더 정체 응답 3번 (정책 중 0.00 %). 5주기 연속이면 Radxa가 멈춤.
- ℹ 정책을 켜지 않은 기록입니다 (이동·유지만).
- ℹ 엔코더 읽기가 8 ms 기다림 한도에 닿은 표본이 있습니다 (최대 8.4 ms).
- ✓ 주기 최대 20.1 ms (30 ms 넘은 적 없음).

## 개요

- 폴더: `logs\policy_walk_20261215_164209_real_clamp12_viblift+stopturn6_12Nm`
- 파일: real_walk.npz, real_walk_io.npz, status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-12-15T16:42:09.536, 시작 명령: [0.0, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12_viblift + 회전 정책 real_clamp12_stopturn6 (서기·회전, Radxa가 명령에 따라 바꿈) (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m (보낸 목표를 t_send·t_read 시각으로 맞춤 (4/4주기))
- 주기 4개, 0.1 s: 이동 0.1 s → 유지 0.0 s → 정책 0.0 s
- Radxa 멈춘 이유 (npz): `driver errors ['leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음']`
- GUI 이벤트: `멈춤: driver errors ['leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음']`
- meta.json ↔ npz: 관절 순서 같음, 부호 차이 0, 영점 차이 0.00e+00 turn

## 1. 타이밍·통신

Radxa 루프 (npz): 주기 = 이웃한 주기 시작 간격, 작업 = 한 주기에서 읽기+정책+전송에 든 시간

| 단계 | 주기 수 | 주기 p50 ms | p99 | 최대 | >25 ms | >30 ms | >30 연속 | 작업 p50 ms | p99 | 최대 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동 | 3 | 20.00 | 20.10 | 20.10 | 0 | 0 | 0 | 10.49 | 13.75 | 13.82 |


엔코더 정체 응답 (움직이는 중인데 값이 직전 주기와 완전히 같음 = 8 ms 안에 새 응답 못 받음, 지난 값 사용)

정체 응답이 있는 주기 3개, 그중 6개 넘는 관절이 한꺼번에 정체 (읽기를 통째로 놓침, 보통 Radxa 쪽 지연) 0개

| 관절 | node | 이동 | 유지 | 정책 | 연속 최대 |
|---|---|---|---|---|---|
| R hip pitch | 6 | 3 | 0 | 0 | 3 |


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 4 | 0.00 | 8.12 | 8.37 | 2.90 | 8.06 | 8.20 | 5 |

## 2. IMU

| 단계 | 기울기 평균° | p95 | 최대 | 앞 숙임 평균° | 오른쪽 기울기 평균° | 중력 평균 (x y z) | 자이로 평균 °/s (x y z) | |자이로| p99 °/s |
|---|---|---|---|---|---|---|---|---|
| 이동 | 1.3 | 1.4 | 1.4 | 1.3 | 0.4 | 0.022 -0.007 -1.000 | -0.367 1.215 -0.739 | 0.7 1.9 1.7 |


쿼터니언 크기 1.0000~1.0000. 앞으로 숙이면 중력 x > 0, 오른쪽으로 기울면 중력 y < 0 (절차서 4절). 이동·유지는 매단 상태라 몸통이 하네스에 따라 기울 수 있음.


IMU ↔ 다리 기구학: 디딤발 발바닥이 바닥에 평평하다고 보고 관절 각(MJCF)으로 계산한 몸통 기울기와 IMU를 비교. 서기 자세는 hip+knee+ankle pitch 합이 0이라 발이 평평하면 몸통이 수직. 차이가 일정하면 IMU 장착(또는 가속도계) 기울기, 영점 오차 합, 발이 평평하지 않음(하네스가 몸통을 당김) 중 하나. 발이 바닥에 닿아 체중이 실렸을 때만 의미.

| 구간 | IMU 앞° | 기구학 앞° | 차이° | IMU 오른쪽° | 기구학 오른쪽° | 차이° |
|---|---|---|---|---|---|---|

## 3. 서기 자세 (S2)

시작 자세 (첫 주기, deg): L hip roll +4.2, L hip yaw +4.8, L hip pitch -0.9, L knee pitch -4.8, L ankle pitch -7.7, L ankle roll -0.4, R hip roll +3.9, R hip yaw +0.8, R hip pitch +0.5, R knee pitch +0.1, R ankle pitch +5.2, R ankle roll +11.1

유지 구간이 짧아 S2 판정 안 함.

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: 엔코더 응답 59개가 npz 값과 정확히 일치 → t_npz = t_gui − 703.900 s (차이 p5–p95 -14~+1487 ms)


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| 0.03 | CLOSED_LOOP_CONTROL | 0 | 11개: R ankle pitch, L hip yaw, L knee pitch, R knee pitch, L hip roll, R hip roll, R hip yaw, L ankle pitch, L ankle roll, R ankle roll, L hip pitch |
| 0.16 | IDLE | 0 | 11개: L knee pitch, L hip yaw, R ankle pitch, L hip roll, R hip roll, R hip yaw, L hip pitch, R knee pitch, L ankle pitch, L ankle roll, R ankle roll |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 92 | 0.16 | 0.17 | 0.62 | 11.94 | 0.0 | – | – |
| L hip yaw | 3 | 20 | 0.06 | 0.06 | 0.16 | 11.94 | 0.0 | – | – |
| L ankle roll | 13 | 20 | 0.14 | 0.14 | 0.17 | 9.57 | 0.0 | – | – |
| R hip yaw | 4 | 23 | 0.10 | 0.11 | 0.20 | 11.94 | 0.0 | – | – |
| R knee pitch | 8 | 20 | 0.53 | 0.54 | 0.73 | 11.94 | 0.0 | – | – |
| R ankle roll | 14 | 23 | 0.26 | 0.27 | 0.22 | 9.57 | 0.0 | – | – |


버스 전압 (Vbus, 2 s마다 node별): 최소 24.69 V, 중앙 24.87 V, 최대 25.07 V, 표본 35개

## 7. 멈추기 직전

마지막 2 s (0.2 s 간격 + 마지막 주기). 멈춘 이유: `driver errors ['leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음']`. 안전 정지를 일으킨 주기는 기록되지 않음 (기록 전에 멈춤).

| t s | 단계 | 기울기° | 앞 숙임° | 오른쪽° | 최대 |오차|° | 최대 |τ| N·m | 포화 관절 수 | 작업 ms | 명령 |
|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 이동 | 1.3 | 1.2 | 0.4 | L hip roll 0 | L hip roll 0.0 | 0 | 10.2 | 0.00 0.00 0.00 |
| 0.06 | 이동 | 1.4 | 1.3 | 0.4 | R knee pitch 0 | L hip pitch 0.6 | 0 | 10.5 | 0.00 0.00 0.00 |

## 8. 이벤트·GUI 기록

events.txt
```
16:42:09.542 [npz -0.89 s] 시작 요청 (수동조작: real_clamp12_viblift 걷기 + real_clamp12_stopturn6 멈춤·서기·회전, 정책을 켜면 서기, 영점 가동범위 기반 팀 영점 (12-08), 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.6265, L hip yaw 부호 -1 영점 0.3061, L hip pitch 부호 -1 영점 0.6793, L knee pitch 부호 -1 영점 0.4682, L ankle pitch 부호 -1 영점 -0.8750, L ankle roll 부호 -1 영점 0.2123, R hip roll 부호 -1 영점 0.0897, R hip 
16:42:10.085 [npz -0.34 s] Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12_viblift, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
16:42:10.586 [npz +0.16 s] 목표를 자른 주기 0 / 6, 추종 오차 최대 0.5°, 버스 전압 최저 24.69 V (node 6)
16:42:10.587 [npz +0.16 s] 멈춤: driver errors ['leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음']
16:42:11.718 [npz +1.29 s] Radxa 기록 → logs/policy_walk_20261215_164209_real_clamp12_viblift+stopturn6_12Nm/real_walk.npz (8 KB) + real_walk_io.npz
```

gui_log.txt 중 경고·Radxa 줄
```
   703.556 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261215_164209_real_clamp12_viblift-stopturn6_12Nm.npz', 'policy': 'real_clamp12_viblift', 'turn_policy': 'real_clamp12_stopturn6', 'stand_policy': 'turn', 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
   704.057 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'stopped', 'reason': "driver errors ['leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음']", 'log': '/home/radxa/motor_bridge/logs/real_walk_20261215_164209_real_clamp12_viblift-stopturn6_12Nm.npz', 'log_size': 9110, 'io_log': '/home/radxa/motor_bridge/logs/real_walk_20261215_164209_real_clamp12_viblift-stopturn6_12Nm_io.npz', 'clamp_cycles': 0, 'sent': 6, 'policy': 'real_clamp12_viblift', 'turn_policy': 'real_clamp12_stopturn6', 'track_err_max_deg': 0.5}
   704.057 [CAN] [Radxa] stopped: driver errors ['leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음']; log -> /home/radxa/motor_bridge/logs/real_walk_20261215_164209_real_clamp12_viblift-stopturn6_12Nm.npz
   704.059 [GUI] 정책 보행: 멈춤: driver errors ['leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음']
```

## 그림

![overview.png](overview.png)
![joints.png](joints.png)
![torque.png](torque.png)
![last_seconds.png](last_seconds.png)
