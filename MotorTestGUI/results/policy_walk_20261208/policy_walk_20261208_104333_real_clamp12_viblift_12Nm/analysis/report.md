# 정책 보행 기록 분석: policy_walk_20261208_104333_real_clamp12_viblift_12Nm

## 한눈에

- ⚠ Radxa 매 주기 기록(real_walk.npz)이 없습니다 (가져오기 실패 또는 시작 실패). GUI 기록: 멈춤: 연결 끊김 (Radxa가 정책을 멈추고 힘을 풂)
- ⚠ Iq 명령이 학습 한계 12 N·m에 해당하는 전류(6512 11.94 A, 발목 9.57 A)를 넘음: L knee pitch 13.4 A, R knee pitch 18.0 A. 드라이버 전류 한계는 18 A 그대로 (ODrive 0.5.1의 CAN 0x00F는 속도 한계만 바꿈); 목표 자르기는 정책 주기마다 한 번이라 주기 사이에는 넘을 수 있음 (학습도 같음).
- ℹ 엔코더 읽기가 8 ms 기다림 한도에 닿은 표본이 있습니다 (최대 8.4 ms).

## 개요

- 폴더: `logs\policy_walk_20261208_104333_real_clamp12_viblift_12Nm`
- 파일: status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-12-08T10:43:33.129, 시작 명령: [0.1, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12_viblift (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m
- **real_walk.npz 없음** → status.csv·events.txt만 봄. Radxa에서 가져오기: `python analysis\policy_walk_report.py --fetch logs\policy_walk_20261208_104333_real_clamp12_viblift_12Nm`
- GUI 이벤트: `멈춤: 연결 끊김 (Radxa가 정책을 멈추고 힘을 풂)`

## 1. 타이밍·통신


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 40 | 5.50 | 7.72 | 8.38 | 2.90 | 35.28 | 54.00 | 1 |
| 유지 | 227 | 5.56 | 7.83 | 8.35 | 3.00 | 6.07 | 7.10 | 0 |
| 정책 | 64 | 5.49 | 7.27 | 7.33 | 3.05 | 6.77 | 6.90 | 0 |

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: npz 없음 → GUI 시각 그대로


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| 86.80 (GUI 시각) | CLOSED_LOOP_CONTROL | 0 | 12개: L ankle pitch, L hip roll, R hip roll, L hip yaw, R hip yaw, L hip pitch, R hip pitch, L knee pitch, R knee pitch, R ankle pitch, L ankle roll, R ankle roll |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 50 | 2.14 | 5.02 | 5.32 | 11.94 | 0.0 | – | – |
| L hip yaw | 3 | 10 | 2.58 | 6.56 | 7.04 | 11.94 | 0.0 | – | – |
| L hip pitch | 5 | 10 | 2.57 | 11.43 | 11.75 | 11.94 | 0.3 | – | – |
| L knee pitch | 7 | 10 | 4.59 | 14.69 | 13.41 | 11.94 | 0.9 | – | – |
| L ankle pitch | 11 | 10 | 1.70 | 6.54 | 6.60 | 9.57 | 0.0 | – | – |
| L ankle roll | 13 | 10 | 1.54 | 3.24 | 3.72 | 9.57 | 0.0 | – | – |
| R hip roll | 2 | 10 | 2.47 | 6.37 | 6.31 | 11.94 | 0.0 | – | – |
| R hip yaw | 4 | 10 | 2.30 | 4.86 | 7.63 | 11.94 | 0.0 | – | – |
| R hip pitch | 6 | 10 | 2.43 | 9.93 | 10.69 | 11.94 | 0.0 | – | – |
| R knee pitch | 8 | 10 | 5.99 | 15.06 | 18.00 | 11.94 | 0.6 | – | – |
| R ankle pitch | 12 | 10 | 2.09 | 8.39 | 9.43 | 9.57 | 0.3 | – | – |
| R ankle roll | 14 | 10 | 1.72 | 3.31 | 3.23 | 9.57 | 0.0 | – | – |


버스 전압 (Vbus, 2 s마다 node별): 최소 22.17 V, 중앙 22.58 V, 최대 22.78 V, 표본 825개

## 8. 이벤트·GUI 기록

events.txt
```
10:43:33.166 시작 요청 (정책 real_clamp12_viblift, 앞으로 0.10 m/s, 영점 이 PC 영점, 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.5236, L hip yaw 부호 -1 영점 0.2441, L hip pitch 부호 -1 영점 2.8354, L knee pitch 부호 -1 영점 -3.3998, L ankle pitch 부호 -1 영점 1.9838, L ankle roll 부호 -1 영점 0.2539, R hip roll 부호 -1 영점 1.0262, R hip yaw 부호 -1 영점 0.3778, R hip pitch 부호 -1 영점 -2.1488,
10:43:33.820 Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12_viblift, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
10:43:37.447 앞으로 걷는 속도 0.20 m/s
10:43:38.123 서기 자세 도달, 유지 중 (발이 바닥에 닿으면 '정책 켜기')
10:44:01.138 정책 켜기 (발이 바닥에 닿음, IMU 앞 숙임 -4.1° 오른쪽 +1.3°)
10:44:01.246 정책 보행 시작
10:44:08.692 멈춤: 연결 끊김 (Radxa가 정책을 멈추고 힘을 풂)
```

gui_log.txt 중 경고·Radxa 줄
```
    86.491 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261208_104333_real_clamp12_viblift_12Nm.npz', 'policy': 'real_clamp12_viblift', 'turn_policy': None, 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
   121.351 [CAN] [Radxa] client_loop: send disconnect: Connection reset
   121.358 [CAN] ⚠ Radxa 중계 프로그램이 끝났습니다 (SSH 끊김)
   121.358 [CAN] CAN 통신 오류: Radxa 중계 프로그램이 끝났습니다 (SSH 끊김)
   121.360 [GUI] 정책 보행: 멈춤: 연결 끊김 (Radxa가 정책을 멈추고 힘을 풂)
```
