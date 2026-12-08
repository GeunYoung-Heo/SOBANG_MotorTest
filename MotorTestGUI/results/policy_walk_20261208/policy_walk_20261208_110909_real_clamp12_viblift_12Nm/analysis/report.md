# 정책 보행 기록 분석: policy_walk_20261208_110909_real_clamp12_viblift_12Nm

## 한눈에

- ℹ 정책을 켜지 않은 기록입니다 (이동·유지만).
- ℹ 운영자·GUI 쪽에서 멈춤: 멈춤: 정책 보행 '멈춤' 버튼
- ℹ 엔코더 정체 응답 45번 (정책 중 0.00 %). 5주기 연속이면 Radxa가 멈춤.
- ℹ 엔코더 읽기가 8 ms 기다림 한도에 닿은 표본이 있습니다 (최대 8.8 ms).
- ✓ 주기 최대 21.5 ms (30 ms 넘은 적 없음).
- ✓ S2: 유지 중 모든 관절이 서기 목표 1° 안 (최대 0.80°).

## 개요

- 폴더: `logs\policy_walk_20261208_110909_real_clamp12_viblift_12Nm`
- 파일: real_walk.npz, real_walk_io.npz, status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-12-08T11:09:09.443, 시작 명령: [0.2, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12_viblift (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m (보낸 목표를 t_send·t_read 시각으로 맞춤 (317/318주기))
- 주기 318개, 6.4 s: 이동 4.0 s → 유지 2.4 s → 정책 0.0 s
- Radxa 멈춘 이유 (npz): `stop requested`
- GUI 이벤트: `멈춤: 정책 보행 '멈춤' 버튼`
- meta.json ↔ npz: 관절 순서 같음, 부호 차이 0, 영점 차이 0.00e+00 turn

## 1. 타이밍·통신

Radxa 루프 (npz): 주기 = 이웃한 주기 시작 간격, 작업 = 한 주기에서 읽기+정책+전송에 든 시간

| 단계 | 주기 수 | 주기 p50 ms | p99 | 최대 | >25 ms | >30 ms | >30 연속 | 작업 p50 ms | p99 | 최대 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동 | 199 | 20.00 | 20.86 | 21.07 | 0 | 0 | 0 | 7.79 | 13.54 | 14.23 |
| 유지 | 118 | 20.00 | 20.75 | 21.52 | 0 | 0 | 0 | 8.07 | 13.86 | 14.09 |


엔코더 정체 응답 (움직이는 중인데 값이 직전 주기와 완전히 같음 = 8 ms 안에 새 응답 못 받음, 지난 값 사용)

정체 응답이 있는 주기 28개, 그중 6개 넘는 관절이 한꺼번에 정체 (읽기를 통째로 놓침, 보통 Radxa 쪽 지연) 0개

| 관절 | node | 이동 | 유지 | 정책 | 연속 최대 |
|---|---|---|---|---|---|
| L hip roll | 1 | 0 | 1 | 0 | 1 |
| L knee pitch | 7 | 2 | 2 | 0 | 1 |
| L ankle pitch | 11 | 2 | 3 | 0 | 1 |
| L ankle roll | 13 | 8 | 9 | 0 | 1 |
| R knee pitch | 8 | 0 | 2 | 0 | 1 |
| R ankle pitch | 12 | 3 | 4 | 0 | 1 |
| R ankle roll | 14 | 5 | 4 | 0 | 1 |


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 40 | 5.20 | 8.65 | 8.82 | 3.25 | 43.75 | 67.50 | 1 |
| 유지 | 24 | 5.01 | 7.69 | 8.19 | 2.85 | 4.75 | 4.80 | 1 |

## 2. IMU

| 단계 | 기울기 평균° | p95 | 최대 | 앞 숙임 평균° | 오른쪽 기울기 평균° | 중력 평균 (x y z) | 자이로 평균 °/s (x y z) | |자이로| p99 °/s |
|---|---|---|---|---|---|---|---|---|
| 이동 | 0.4 | 0.8 | 0.9 | -0.2 | 0.2 | -0.004 -0.003 -1.000 | -0.018 0.255 -0.110 | 1.7 1.9 2.7 |
| 유지 | 0.3 | 0.5 | 0.5 | 0.2 | 0.3 | 0.003 -0.004 -1.000 | 0.154 -0.074 -0.010 | 1.2 1.3 2.7 |


쿼터니언 크기 1.0000~1.0000. 앞으로 숙이면 중력 x > 0, 오른쪽으로 기울면 중력 y < 0 (절차서 4절). 이동·유지는 매단 상태라 몸통이 하네스에 따라 기울 수 있음.


자이로 ↔ 쿼터니언 변화 (같은 축이면 상관·기울기 > 0; 걸을 때는 표본 시각 차이로 0.7–0.9도 정상. 축 혼동·부호 오류 점검용)

| 축 | 쿼터니언 각속도 표준편차 rad/s | 상관 | 기울기 (자이로/쿼터니언) |
|---|---|---|---|
| x | 0.013 | 움직임 작음 | – |
| y | 0.017 | 움직임 작음 | – |
| z | 0.019 | 움직임 작음 | – |


IMU ↔ 다리 기구학: 디딤발 발바닥이 바닥에 평평하다고 보고 관절 각(MJCF)으로 계산한 몸통 기울기와 IMU를 비교. 서기 자세는 hip+knee+ankle pitch 합이 0이라 발이 평평하면 몸통이 수직. 차이가 일정하면 IMU 장착(또는 가속도계) 기울기, 영점 오차 합, 발이 평평하지 않음(하네스가 몸통을 당김) 중 하나. 발이 바닥에 닿아 체중이 실렸을 때만 의미.

| 구간 | IMU 앞° | 기구학 앞° | 차이° | IMU 오른쪽° | 기구학 오른쪽° | 차이° |
|---|---|---|---|---|---|---|
| 유지 마지막 3 s (정책 켜기 직전) | 0.2 | -1.0 | 1.1 | 0.3 | 0.0 | 0.2 |

## 3. 서기 자세 (S2)

시작 자세 (첫 주기, deg): L hip roll -4.3, L hip yaw -3.0, L hip pitch +2.3, L knee pitch +2.1, L ankle pitch -7.3, L ankle roll -0.8, R hip roll -2.6, R hip yaw +1.3, R hip pitch +3.1, R knee pitch -2.4, R ankle pitch +1.7, R ankle roll -3.6

유지 구간 4.5~6.3 s (93주기, 유지 시작 0.5 s 뒤부터). 목표−실제 = 서기 자세 − 엔코더 (드라이버 PD가 남긴 오차), τ = Kp·오차 − Kd·속도

| 관절 | 서기 목표° | 실제 평균° | 목표−실제 평균° | 표준편차° | PD 토크 평균 N·m | 좌우 합° (L+R) |
|---|---|---|---|---|---|---|
| L hip roll | 0.00 | -0.48 | 0.48 | 0.00 | 0.84 | -0.68 |
| L hip yaw | 0.00 | -0.29 | 0.29 | 0.00 | 0.49 | -0.11 |
| L hip pitch | 14.08 | 13.65 | 0.44 | 0.00 | 0.76 | 0.36 |
| L knee pitch | -22.92 | -22.62 | -0.30 | 0.01 | -0.50 | 0.02 |
| L ankle pitch | 8.84 | 8.49 | 0.35 | 0.12 | 0.40 | 0.10 |
| L ankle roll | 0.00 | -0.42 | 0.42 | 0.00 | 0.56 | -0.68 |
| R hip roll | 0.00 | -0.20 | 0.20 | 0.00 | 0.32 |  |
| R hip yaw | 0.00 | 0.18 | -0.18 | 0.00 | -0.19 |  |
| R hip pitch | -14.08 | -13.28 | -0.80 | 0.00 | -1.35 |  |
| R knee pitch | 22.92 | 22.64 | 0.28 | 0.00 | 0.52 |  |
| R ankle pitch | -8.84 | -8.39 | -0.45 | 0.00 | -0.55 |  |
| R ankle roll | 0.00 | -0.26 | 0.26 | 0.00 | 0.30 |  |


좌우 합: 오른쪽 관절은 왼쪽의 거울(부호 반대)이라 대칭이면 0. 최대 0.68°.

이동 끝 (서기 목표 도달 직후) 목표−실제°: L hip roll +0.5, L hip yaw +0.3, L hip pitch +0.8, L knee pitch -0.9, L ankle pitch +0.6, L ankle roll +0.4, R hip roll +0.2, R hip yaw -0.2, R hip pitch -1.0, R knee pitch +0.9, R ankle pitch -0.6, R ankle roll +0.3

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: 엔코더 응답 3120개가 npz 값과 정확히 일치 → t_npz = t_gui − 31.032 s (차이 p5–p95 -2~+17 ms)


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| 0.08 | CLOSED_LOOP_CONTROL | 0 | 12개: R ankle pitch, R hip roll, L hip yaw, R hip pitch, L ankle pitch, R ankle roll, L knee pitch, R hip yaw, R knee pitch, L hip roll, L hip pitch, L ankle roll |
| 6.39 | IDLE | 0 | 12개: R ankle pitch, L hip roll, R hip roll, L hip yaw, R hip pitch, L knee pitch, L ankle pitch, R ankle roll, R hip yaw, L hip pitch, R knee pitch, L ankle roll |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 50 | 0.97 | 1.14 | 1.99 | 11.94 | 0.0 | 0.73 | 0.47 |
| L hip yaw | 3 | 10 | 0.69 | 0.75 | 1.44 | 11.94 | 0.0 | 0.54 | 0.14 |
| L hip pitch | 5 | 10 | 1.08 | 1.27 | 1.98 | 11.94 | 0.0 | 0.74 | 0.17 |
| L knee pitch | 7 | 10 | 0.91 | 0.99 | 1.70 | 11.94 | 0.0 | -0.64 | -0.28 |
| L ankle pitch | 11 | 10 | 0.63 | 0.70 | 0.92 | 9.57 | 0.0 | 0.97 | 0.41 |
| L ankle roll | 13 | 10 | 0.51 | 0.56 | 0.75 | 9.57 | 0.0 | 0.75 | 0.50 |
| R hip roll | 2 | 10 | 0.70 | 0.78 | 1.30 | 11.94 | 0.0 | 0.47 | 0.24 |
| R hip yaw | 4 | 10 | 0.83 | 1.01 | 1.76 | 11.94 | 0.0 | 0.50 | 0.31 |
| R hip pitch | 6 | 10 | 1.50 | 1.64 | 2.09 | 11.94 | 0.0 | 0.92 | 0.16 |
| R knee pitch | 8 | 10 | 0.79 | 1.10 | 1.66 | 11.94 | 0.0 | -0.63 | -0.29 |
| R ankle pitch | 12 | 10 | 0.66 | 0.70 | 0.98 | 9.57 | 0.0 | -0.82 | -0.30 |
| R ankle roll | 14 | 10 | 0.71 | 0.89 | 0.89 | 9.57 | 0.0 | 0.82 | 0.61 |


버스 전압 (Vbus, 2 s마다 node별): 최소 22.33 V, 중앙 22.61 V, 최대 22.78 V, 표본 188개

## 7. 멈추기 직전

마지막 2 s (0.2 s 간격 + 마지막 주기). 멈춘 이유: `stop requested`. 안전 정지를 일으킨 주기는 기록되지 않음 (기록 전에 멈춤).

| t s | 단계 | 기울기° | 앞 숙임° | 오른쪽° | 최대 |오차|° | 최대 |τ| N·m | 포화 관절 수 | 작업 ms | 명령 |
|---|---|---|---|---|---|---|---|---|---|
| 4.34 | 유지 | 0.2 | 0.2 | 0.1 | R hip pitch 1 | L hip roll 1.1 | 0 | 11.5 | 0.00 0.00 0.00 |
| 4.54 | 유지 | 0.3 | 0.2 | 0.2 | R hip pitch 1 | L knee pitch 1.0 | 0 | 10.4 | 0.00 0.00 0.00 |
| 4.74 | 유지 | 0.3 | 0.2 | 0.2 | R hip pitch 1 | R hip pitch 1.4 | 0 | 7.2 | 0.00 0.00 0.00 |
| 4.94 | 유지 | 0.4 | 0.3 | 0.3 | R hip pitch 1 | L hip roll 1.1 | 0 | 6.9 | 0.00 0.00 0.00 |
| 5.14 | 유지 | 0.4 | 0.3 | 0.2 | R hip pitch 1 | L hip roll 0.8 | 0 | 7.3 | 0.00 0.00 0.00 |
| 5.34 | 유지 | 0.3 | 0.2 | 0.2 | R hip pitch 1 | L hip roll 1.3 | 0 | 7.3 | 0.00 0.00 0.00 |
| 5.54 | 유지 | 0.4 | 0.2 | 0.3 | R hip pitch 1 | R hip pitch 1.6 | 0 | 6.6 | 0.00 0.00 0.00 |
| 5.74 | 유지 | 0.3 | 0.1 | 0.3 | R hip pitch 1 | R hip pitch 1.4 | 0 | 8.0 | 0.00 0.00 0.00 |
| 5.94 | 유지 | 0.5 | 0.3 | 0.4 | R hip pitch 1 | R knee pitch 1.2 | 0 | 7.2 | 0.00 0.00 0.00 |
| 6.14 | 유지 | 0.4 | 0.1 | 0.4 | R hip pitch 1 | R hip pitch 1.4 | 0 | 8.4 | 0.00 0.00 0.00 |
| 6.34 | 유지 | 0.3 | -0.0 | 0.3 | R hip pitch 1 | R hip pitch 1.9 | 0 | 9.4 | 0.00 0.00 0.00 |
| 6.34 | 유지 | 0.3 | -0.0 | 0.3 | R hip pitch 1 | R hip pitch 1.9 | 0 | 9.4 | 0.00 0.00 0.00 |

## 8. 이벤트·GUI 기록

events.txt
```
11:09:09.448 [npz -0.90 s] 시작 요청 (정책 real_clamp12_viblift, 앞으로 0.20 m/s, 영점 이 PC 영점, 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.5236, L hip yaw 부호 -1 영점 0.2441, L hip pitch 부호 -1 영점 3.8354, L knee pitch 부호 -1 영점 -4.3998, L ankle pitch 부호 -1 영점 1.9838, L ankle roll 부호 -1 영점 1.2539, R hip roll 부호 -1 영점 0.0262, R hip yaw 부호 -1 영점 0.3778, R hip pitch 부호 -1 영점 -3.1488,
11:09:10.082 [npz -0.26 s] Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12_viblift, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
11:09:14.381 [npz +4.03 s] 서기 자세 도달, 유지 중 (발이 바닥에 닿으면 '정책 켜기')
11:09:16.681 [npz +6.34 s] 멈춤 요청: 정책 보행 '멈춤' 버튼
11:09:16.771 [npz +6.43 s] 목표를 자른 주기 0 / 318, 추종 오차 최대 1.2°, 버스 전압 최저 22.33 V (node 6)
11:09:16.772 [npz +6.43 s] 멈춤: 정책 보행 '멈춤' 버튼
11:09:17.594 [npz +7.25 s] Radxa 기록 → logs/policy_walk_20261208_110909_real_clamp12_viblift_12Nm/real_walk.npz (249 KB) + real_walk_io.npz
```

gui_log.txt 중 경고·Radxa 줄
```
    30.766 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261208_110909_real_clamp12_viblift_12Nm.npz', 'policy': 'real_clamp12_viblift', 'turn_policy': None, 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
    37.371 [CAN] 모든 노드 IDLE 명령 (12개, 버스 2개)
    37.381 [CAN] [Radxa] [bridge] 모두 힘 풀기 (정책 멈춤: 정책 보행 '멈춤' 버튼): IDLE 프레임 31개
    37.437 [CAN] [Radxa] stopped: stop requested; log -> /home/radxa/motor_bridge/logs/real_walk_20261208_110909_real_clamp12_viblift_12Nm.npz
    37.457 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'stopped', 'reason': "정책 보행 '멈춤' 버튼", 'log': '/home/radxa/motor_bridge/logs/real_walk_20261208_110909_real_clamp12_viblift_12Nm.npz', 'log_size': 255102, 'io_log': '/home/radxa/motor_bridge/logs/real_walk_20261208_110909_real_clamp12_viblift_12Nm_io.npz', 'clamp_cycles': 0, 'sent': 318, 'policy': 'real_clamp12_viblift', 'turn_policy': None, 'track_err_max_deg': 1.2}
```

## 그림

![overview.png](overview.png)
![joints.png](joints.png)
![torque.png](torque.png)
![last_seconds.png](last_seconds.png)
