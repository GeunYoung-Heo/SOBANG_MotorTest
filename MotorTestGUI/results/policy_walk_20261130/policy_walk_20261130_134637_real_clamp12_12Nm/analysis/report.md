# 정책 보행 기록 분석: policy_walk_20261130_134637_real_clamp12_12Nm

## 한눈에

- ⚠ 정책 켜기 직전(발이 바닥에 닿은 서기 자세) IMU가 다리 기구학보다 앞 -12.6°, 오른쪽 +0.5° 기울어 있음 (학습 IMU 장착 기울기 ±2°). 수평계로 몸통 실제 기울기 확인 필요.
- ℹ 정책을 켜지 않은 기록입니다 (이동·유지만).
- ℹ 운영자·GUI 쪽에서 멈춤: 멈춤: 정책 보행 '멈춤' 버튼
- ℹ 엔코더 정체 응답 99번 (정책 중 0.00 %). 5주기 연속이면 Radxa가 멈춤.
- ℹ 엔코더 읽기가 8 ms 기다림 한도에 닿은 표본이 있습니다 (최대 8.1 ms).
- ℹ 유지(매단 상태) 중 몸통 기울기 앞 -5.7°, 오른쪽 -0.1°. 하네스 때문일 수도 있음. 바닥에 똑바로 세웠을 때도 2°를 넘으면 장착 기울기(학습 ±2°) 확인.
- ✓ 주기 최대 24.2 ms (30 ms 넘은 적 없음).
- ✓ S2: 유지 중 모든 관절이 서기 목표 1° 안 (최대 0.82°).

## 개요

- 폴더: `logs\policy_walk_20261130_134637_real_clamp12_12Nm`
- 파일: real_walk.npz, real_walk_io.npz, status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-11-30T13:46:37.458, 시작 명령: [0.3, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12 (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m (보낸 목표를 t_send·t_read 시각으로 맞춤 (2036/2036주기))
- 주기 2036개, 40.7 s: 이동 4.0 s → 유지 36.7 s → 정책 0.0 s
- Radxa 멈춘 이유 (npz): `stop requested`
- GUI 이벤트: `멈춤: 정책 보행 '멈춤' 버튼`
- meta.json ↔ npz: 관절 순서 같음, 부호 차이 0, 영점 차이 0.00e+00 turn

## 1. 타이밍·통신

Radxa 루프 (npz): 주기 = 이웃한 주기 시작 간격, 작업 = 한 주기에서 읽기+정책+전송에 든 시간

| 단계 | 주기 수 | 주기 p50 ms | p99 | 최대 | >25 ms | >30 ms | >30 연속 | 작업 p50 ms | p99 | 최대 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동 | 199 | 20.00 | 20.50 | 24.19 | 0 | 0 | 0 | 8.21 | 12.62 | 13.44 |
| 유지 | 1836 | 20.00 | 20.47 | 21.69 | 0 | 0 | 0 | 8.39 | 12.44 | 15.31 |


엔코더 정체 응답 (움직이는 중인데 값이 직전 주기와 완전히 같음 = 8 ms 안에 새 응답 못 받음, 지난 값 사용)

정체 응답이 있는 주기 96개, 그중 6개 넘는 관절이 한꺼번에 정체 (읽기를 통째로 놓침, 보통 Radxa 쪽 지연) 0개

| 관절 | node | 이동 | 유지 | 정책 | 연속 최대 |
|---|---|---|---|---|---|
| L hip roll | 1 | 0 | 12 | 0 | 1 |
| L hip yaw | 3 | 0 | 8 | 0 | 1 |
| L hip pitch | 5 | 0 | 5 | 0 | 1 |
| L knee pitch | 7 | 0 | 9 | 0 | 1 |
| L ankle pitch | 11 | 0 | 8 | 0 | 1 |
| L ankle roll | 13 | 2 | 9 | 0 | 1 |
| R hip roll | 2 | 1 | 10 | 0 | 1 |
| R hip yaw | 4 | 0 | 9 | 0 | 1 |
| R hip pitch | 6 | 0 | 3 | 0 | 1 |
| R knee pitch | 8 | 0 | 3 | 0 | 1 |
| R ankle pitch | 12 | 0 | 9 | 0 | 1 |
| R ankle roll | 14 | 1 | 10 | 0 | 1 |


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 40 | 5.45 | 6.87 | 6.91 | 3.60 | 65.81 | 103.60 | 0 |
| 유지 | 363 | 5.25 | 7.29 | 8.12 | 3.10 | 7.01 | 8.00 | 0 |

## 2. IMU

| 단계 | 기울기 평균° | p95 | 최대 | 앞 숙임 평균° | 오른쪽 기울기 평균° | 중력 평균 (x y z) | 자이로 평균 °/s (x y z) | |자이로| p99 °/s |
|---|---|---|---|---|---|---|---|---|
| 이동 | 3.1 | 3.4 | 3.4 | -3.0 | -0.8 | -0.053 0.014 -0.999 | -0.059 0.046 -1.410 | 1.1 1.7 3.5 |
| 유지 | 7.2 | 22.2 | 22.5 | -5.7 | -0.1 | -0.097 0.002 -0.984 | -0.017 0.006 -1.104 | 3.0 22.2 8.1 |


쿼터니언 크기 1.0000~1.0000. 앞으로 숙이면 중력 x > 0, 오른쪽으로 기울면 중력 y < 0 (절차서 4절). 이동·유지는 매단 상태라 몸통이 하네스에 따라 기울 수 있음.


자이로 ↔ 쿼터니언 변화 (같은 축이면 상관·기울기 > 0; 걸을 때는 표본 시각 차이로 0.7–0.9도 정상. 축 혼동·부호 오류 점검용)

| 축 | 쿼터니언 각속도 표준편차 rad/s | 상관 | 기울기 (자이로/쿼터니언) |
|---|---|---|---|
| x | 0.024 | 움직임 작음 | – |
| y | 0.107 | 0.930 | 0.81 |
| z | 0.037 | 0.975 | 0.96 |


IMU ↔ 다리 기구학: 디딤발 발바닥이 바닥에 평평하다고 보고 관절 각(MJCF)으로 계산한 몸통 기울기와 IMU를 비교. 서기 자세는 hip+knee+ankle pitch 합이 0이라 발이 평평하면 몸통이 수직. 차이가 일정하면 IMU 장착(또는 가속도계) 기울기, 영점 오차 합, 발이 평평하지 않음(하네스가 몸통을 당김) 중 하나. 발이 바닥에 닿아 체중이 실렸을 때만 의미.

| 구간 | IMU 앞° | 기구학 앞° | 차이° | IMU 오른쪽° | 기구학 오른쪽° | 차이° |
|---|---|---|---|---|---|---|
| 유지 마지막 3 s (정책 켜기 직전) | -19.0 | -6.4 | -12.6 | 0.5 | 0.0 | 0.5 |

## 3. 서기 자세 (S2)

시작 자세 (첫 주기, deg): L hip roll -2.6, L hip yaw -1.9, L hip pitch -0.5, L knee pitch +1.8, L ankle pitch +0.4, L ankle roll -0.0, R hip roll -0.9, R hip yaw +1.2, R hip pitch -0.4, R knee pitch -0.0, R ankle pitch -1.3, R ankle roll +0.6

유지 구간 4.5~40.7 s (1810주기, 유지 시작 0.5 s 뒤부터). 목표−실제 = 서기 자세 − 엔코더 (드라이버 PD가 남긴 오차), τ = Kp·오차 − Kd·속도

| 관절 | 서기 목표° | 실제 평균° | 목표−실제 평균° | 표준편차° | PD 토크 평균 N·m | 좌우 합° (L+R) |
|---|---|---|---|---|---|---|
| L hip roll | 0.00 | 0.13 | -0.13 | 0.24 | -0.26 | 0.01 |
| L hip yaw | 0.00 | -0.07 | 0.07 | 0.19 | 0.12 | -0.05 |
| L hip pitch | 14.08 | 14.22 | -0.14 | 0.53 | -0.24 | 0.50 |
| L knee pitch | -22.92 | -23.59 | 0.67 | 0.94 | 1.18 | 0.15 |
| L ankle pitch | 8.84 | 9.32 | -0.48 | 1.59 | -0.60 | 0.21 |
| L ankle roll | 0.00 | -0.09 | 0.09 | 0.10 | 0.11 | 0.02 |
| R hip roll | 0.00 | -0.12 | 0.12 | 0.05 | 0.23 |  |
| R hip yaw | 0.00 | 0.02 | -0.02 | 0.06 | -0.03 |  |
| R hip pitch | -14.08 | -13.72 | -0.36 | 0.53 | -0.62 |  |
| R knee pitch | 22.92 | 23.74 | -0.82 | 1.03 | -1.46 |  |
| R ankle pitch | -8.84 | -9.11 | 0.27 | 1.94 | 0.33 |  |
| R ankle roll | 0.00 | 0.10 | -0.10 | 0.22 | -0.12 |  |


좌우 합: 오른쪽 관절은 왼쪽의 거울(부호 반대)이라 대칭이면 0. 최대 0.50°.

이동 끝 (서기 목표 도달 직후) 목표−실제°: L hip roll +0.4, L hip yaw +0.3, L hip pitch +0.5, L knee pitch -0.9, L ankle pitch +0.4, L ankle roll +0.0, R hip roll +0.2, R hip yaw -0.2, R hip pitch -0.7, R knee pitch +0.8, R ankle pitch -0.5, R ankle roll -0.5

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: 엔코더 응답 14641개가 npz 값과 정확히 일치 → t_npz = t_gui − 1389.776 s (차이 p5–p95 -3~+14 ms)


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| -0.01 | CLOSED_LOOP_CONTROL | 0 | 12개: L hip roll, L ankle roll, R ankle pitch, L hip pitch, L knee pitch, L hip yaw, R hip pitch, R knee pitch, L ankle pitch, R ankle roll, R hip roll, R hip yaw |
| 40.78 | IDLE | 0 | 12개: R ankle pitch, L hip pitch, L hip yaw, L knee pitch, R hip pitch, R knee pitch, L ankle pitch, R ankle roll, R hip yaw, L hip roll, R hip roll, L ankle roll |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 10 | 0.86 | 1.15 | 1.96 | 11.94 | 0.0 | 0.49 | 0.66 |
| L hip yaw | 3 | 10 | 0.69 | 0.85 | 1.68 | 11.94 | 0.0 | 0.40 | 0.57 |
| L hip pitch | 5 | 10 | 1.78 | 2.10 | 2.58 | 11.94 | 0.0 | 0.82 | 0.88 |
| L knee pitch | 7 | 10 | 4.30 | 4.68 | 5.27 | 11.94 | 0.0 | -0.95 | -0.97 |
| L ankle pitch | 11 | 10 | 2.52 | 2.78 | 2.95 | 9.57 | 0.0 | 1.00 | 0.99 |
| L ankle roll | 13 | 10 | 0.35 | 0.55 | 0.72 | 9.57 | 0.0 | 0.31 | 0.31 |
| R hip roll | 2 | 10 | 0.45 | 0.67 | 1.48 | 11.94 | 0.0 | 0.21 | 0.12 |
| R hip yaw | 4 | 10 | 0.47 | 1.15 | 1.59 | 11.94 | 0.0 | 0.13 | 0.30 |
| R hip pitch | 6 | 10 | 2.53 | 2.68 | 3.61 | 11.94 | 0.0 | 0.84 | 0.88 |
| R knee pitch | 8 | 10 | 4.87 | 5.23 | 5.79 | 11.94 | 0.0 | -0.95 | -0.97 |
| R ankle pitch | 12 | 50 | 3.56 | 3.82 | 4.08 | 9.57 | 0.0 | -0.99 | -1.00 |
| R ankle roll | 14 | 10 | 0.65 | 0.82 | 1.01 | 9.57 | 0.0 | 0.69 | 0.74 |


버스 전압 (Vbus, 2 s마다 node별): 최소 24.22 V, 중앙 24.55 V, 최대 24.92 V, 표본 1000개

## 7. 멈추기 직전

마지막 2 s (0.2 s 간격 + 마지막 주기). 멈춘 이유: `stop requested`. 안전 정지를 일으킨 주기는 기록되지 않음 (기록 전에 멈춤).

| t s | 단계 | 기울기° | 앞 숙임° | 오른쪽° | 최대 |오차|° | 최대 |τ| N·m | 포화 관절 수 | 작업 ms | 명령 |
|---|---|---|---|---|---|---|---|---|---|
| 38.70 | 유지 | 22.3 | -22.2 | 0.6 | R ankle pitch 4 | L knee pitch 5.3 | 0 | 9.2 | 0.00 0.00 0.00 |
| 38.90 | 유지 | 22.1 | -22.1 | 0.6 | R ankle pitch 4 | L knee pitch 4.8 | 0 | 7.4 | 0.00 0.00 0.00 |
| 39.10 | 유지 | 22.3 | -22.3 | 0.6 | R ankle pitch 4 | R ankle pitch 4.6 | 0 | 7.8 | 0.00 0.00 0.00 |
| 39.30 | 유지 | 22.2 | -22.2 | 0.6 | R ankle pitch 4 | R knee pitch 5.6 | 0 | 7.0 | 0.00 0.00 0.00 |
| 39.50 | 유지 | 22.1 | -22.1 | 0.6 | R ankle pitch 4 | R ankle pitch 4.7 | 0 | 11.3 | 0.00 0.00 0.00 |
| 39.70 | 유지 | 22.0 | -22.0 | 0.4 | R ankle pitch 4 | R knee pitch 4.9 | 0 | 8.0 | 0.00 0.00 0.00 |
| 39.90 | 유지 | 20.4 | -20.4 | 0.6 | R ankle pitch 3 | R knee pitch 3.9 | 0 | 7.2 | 0.00 0.00 0.00 |
| 40.10 | 유지 | 14.8 | -14.8 | 0.5 | R knee pitch 2 | L knee pitch 3.0 | 0 | 9.1 | 0.00 0.00 0.00 |
| 40.30 | 유지 | 10.0 | -10.0 | 0.6 | R knee pitch 1 | R knee pitch 1.7 | 0 | 10.2 | 0.00 0.00 0.00 |
| 40.50 | 유지 | 6.2 | -6.2 | 0.3 | R knee pitch 1 | L knee pitch 1.6 | 0 | 10.1 | 0.00 0.00 0.00 |
| 40.70 | 유지 | 2.0 | -2.0 | -0.2 | L ankle pitch 1 | L knee pitch 1.7 | 0 | 10.8 | 0.00 0.00 0.00 |
| 40.70 | 유지 | 2.0 | -2.0 | -0.2 | L ankle pitch 1 | L knee pitch 1.7 | 0 | 10.8 | 0.00 0.00 0.00 |

## 8. 이벤트·GUI 기록

events.txt
```
13:46:37.461 [npz -0.27 s] 시작 요청 (정책 real_clamp12, 앞으로 0.30 m/s, 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.5236, L hip yaw 부호 -1 영점 0.2441, L hip pitch 부호 -1 영점 4.1448, L knee pitch 부호 -1 영점 -4.3998, L ankle pitch 부호 -1 영점 2.1250, L ankle roll 부호 -1 영점 0.2539, R hip roll 부호 -1 영점 1.0262, R hip yaw 부호 -1 영점 1.3778, R hip pitch 부호 -1 영점 -3.6290, R knee pitch 부호 -1 
13:46:37.536 [npz -0.20 s] Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
13:46:41.785 [npz +4.05 s] 서기 자세 도달, 유지 중 (발이 바닥에 닿으면 '정책 켜기')
13:47:18.445 [npz +40.71 s] 멈춤 요청: 정책 보행 '멈춤' 버튼
13:47:18.661 [npz +40.92 s] 목표를 자른 주기 0 / 2037, 추종 오차 최대 3.6°, 버스 전압 최저 24.22 V (node 6)
13:47:18.662 [npz +40.93 s] 멈춤: 정책 보행 '멈춤' 버튼
13:47:19.534 [npz +41.80 s] Radxa 기록 → logs/policy_walk_20261130_134637_real_clamp12_12Nm/real_walk.npz (1564 KB) + real_walk_io.npz
```

gui_log.txt 중 경고·Radxa 줄
```
  1389.579 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261130_134637_real_clamp12_12Nm.npz', 'policy': 'real_clamp12', 'turn_policy': None, 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
  1430.490 [CAN] 모든 노드 IDLE 명령 (12개, 버스 2개)
  1430.506 [CAN] [Radxa] [bridge] 모두 힘 풀기 (정책 멈춤: 정책 보행 '멈춤' 버튼): IDLE 프레임 48개
  1430.603 [CAN] [Radxa] stopped: stop requested; log -> /home/radxa/motor_bridge/logs/real_walk_20261130_134637_real_clamp12_12Nm.npz
  1430.690 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'stopped', 'reason': "정책 보행 '멈춤' 버튼", 'log': '/home/radxa/motor_bridge/logs/real_walk_20261130_134637_real_clamp12_12Nm.npz', 'log_size': 1602014, 'io_log': '/home/radxa/motor_bridge/logs/real_walk_20261130_134637_real_clamp12_12Nm_io.npz', 'clamp_cycles': 0, 'sent': 2037, 'policy': 'real_clamp12', 'turn_policy': None, 'track_err_max_deg': 3.6}
```

## 그림

![overview.png](overview.png)
![joints.png](joints.png)
![torque.png](torque.png)
![last_seconds.png](last_seconds.png)
