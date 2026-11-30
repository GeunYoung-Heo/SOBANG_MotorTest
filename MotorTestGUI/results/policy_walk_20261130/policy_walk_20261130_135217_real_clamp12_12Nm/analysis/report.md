# 정책 보행 기록 분석: policy_walk_20261130_135217_real_clamp12_12Nm

## 한눈에

- ⚠ 정책 켜기 직전(발이 바닥에 닿은 서기 자세) IMU가 다리 기구학보다 앞 +18.9°, 오른쪽 -0.4° 기울어 있음 (학습 IMU 장착 기울기 ±2°). 수평계로 몸통 실제 기울기 확인 필요.
- ⚠ S2: 서기 자세 목표와 1° 넘게 차이: L ankle pitch -1.2° (마찰 0.36 N·m ≈ 0.2°, 다리 무게 포함).
- ℹ 정책을 켜지 않은 기록입니다 (이동·유지만).
- ℹ 운영자·GUI 쪽에서 멈춤: 멈춤: 정책 보행 '멈춤' 버튼
- ℹ 엔코더 정체 응답 137번 (정책 중 0.00 %). 5주기 연속이면 Radxa가 멈춤.
- ℹ 엔코더 읽기가 8 ms 기다림 한도에 닿은 표본이 있습니다 (최대 8.9 ms).
- ℹ 유지(매단 상태) 중 몸통 기울기 앞 +10.6°, 오른쪽 -0.3°. 하네스 때문일 수도 있음. 바닥에 똑바로 세웠을 때도 2°를 넘으면 장착 기울기(학습 ±2°) 확인.
- ✓ 주기 최대 25.8 ms (30 ms 넘은 적 없음).

## 개요

- 폴더: `logs\policy_walk_20261130_135217_real_clamp12_12Nm`
- 파일: real_walk.npz, real_walk_io.npz, status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-11-30T13:52:17.199, 시작 명령: [0.3, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12 (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m (보낸 목표를 t_send·t_read 시각으로 맞춤 (2120/2121주기))
- 주기 2121개, 42.4 s: 이동 4.0 s → 유지 38.4 s → 정책 0.0 s
- Radxa 멈춘 이유 (npz): `stop requested`
- GUI 이벤트: `멈춤: 정책 보행 '멈춤' 버튼`
- meta.json ↔ npz: 관절 순서 같음, 부호 차이 0, 영점 차이 0.00e+00 turn

## 1. 타이밍·통신

Radxa 루프 (npz): 주기 = 이웃한 주기 시작 간격, 작업 = 한 주기에서 읽기+정책+전송에 든 시간

| 단계 | 주기 수 | 주기 p50 ms | p99 | 최대 | >25 ms | >30 ms | >30 연속 | 작업 p50 ms | p99 | 최대 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동 | 199 | 20.00 | 20.15 | 20.66 | 0 | 0 | 0 | 9.34 | 12.69 | 13.77 |
| 유지 | 1921 | 20.00 | 20.53 | 25.78 | 1 | 0 | 0 | 9.13 | 12.60 | 15.19 |


엔코더 정체 응답 (움직이는 중인데 값이 직전 주기와 완전히 같음 = 8 ms 안에 새 응답 못 받음, 지난 값 사용)

정체 응답이 있는 주기 127개, 그중 6개 넘는 관절이 한꺼번에 정체 (읽기를 통째로 놓침, 보통 Radxa 쪽 지연) 0개

| 관절 | node | 이동 | 유지 | 정책 | 연속 최대 |
|---|---|---|---|---|---|
| L hip roll | 1 | 0 | 7 | 0 | 1 |
| L hip yaw | 3 | 0 | 7 | 0 | 1 |
| L hip pitch | 5 | 0 | 15 | 0 | 2 |
| L knee pitch | 7 | 0 | 4 | 0 | 1 |
| L ankle pitch | 11 | 0 | 10 | 0 | 1 |
| L ankle roll | 13 | 1 | 17 | 0 | 1 |
| R hip roll | 2 | 2 | 11 | 0 | 1 |
| R hip yaw | 4 | 0 | 12 | 0 | 1 |
| R hip pitch | 6 | 0 | 10 | 0 | 1 |
| R knee pitch | 8 | 1 | 5 | 0 | 1 |
| R ankle pitch | 12 | 1 | 12 | 0 | 1 |
| R ankle roll | 14 | 3 | 19 | 0 | 1 |


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 40 | 6.29 | 8.67 | 8.87 | 2.75 | 6.16 | 6.20 | 1 |
| 유지 | 379 | 6.25 | 7.89 | 8.50 | 3.00 | 6.22 | 7.20 | 0 |

## 2. IMU

| 단계 | 기울기 평균° | p95 | 최대 | 앞 숙임 평균° | 오른쪽 기울기 평균° | 중력 평균 (x y z) | 자이로 평균 °/s (x y z) | |자이로| p99 °/s |
|---|---|---|---|---|---|---|---|---|
| 이동 | 2.3 | 2.9 | 3.0 | -2.2 | 0.4 | -0.039 -0.007 -0.999 | 0.118 0.307 -0.698 | 4.5 5.7 12.8 |
| 유지 | 12.8 | 22.9 | 23.0 | 10.6 | -0.3 | 0.180 0.004 -0.963 | -0.061 0.519 -1.076 | 3.4 9.2 6.1 |


쿼터니언 크기 1.0000~1.0000. 앞으로 숙이면 중력 x > 0, 오른쪽으로 기울면 중력 y < 0 (절차서 4절). 이동·유지는 매단 상태라 몸통이 하네스에 따라 기울 수 있음.


자이로 ↔ 쿼터니언 변화 (같은 축이면 상관·기울기 > 0; 걸을 때는 표본 시각 차이로 0.7–0.9도 정상. 축 혼동·부호 오류 점검용)

| 축 | 쿼터니언 각속도 표준편차 rad/s | 상관 | 기울기 (자이로/쿼터니언) |
|---|---|---|---|
| x | 0.018 | 움직임 작음 | – |
| y | 0.043 | 0.903 | 0.80 |
| z | 0.032 | 0.978 | 0.98 |


IMU ↔ 다리 기구학: 디딤발 발바닥이 바닥에 평평하다고 보고 관절 각(MJCF)으로 계산한 몸통 기울기와 IMU를 비교. 서기 자세는 hip+knee+ankle pitch 합이 0이라 발이 평평하면 몸통이 수직. 차이가 일정하면 IMU 장착(또는 가속도계) 기울기, 영점 오차 합, 발이 평평하지 않음(하네스가 몸통을 당김) 중 하나. 발이 바닥에 닿아 체중이 실렸을 때만 의미.

| 구간 | IMU 앞° | 기구학 앞° | 차이° | IMU 오른쪽° | 기구학 오른쪽° | 차이° |
|---|---|---|---|---|---|---|
| 유지 마지막 3 s (정책 켜기 직전) | 21.7 | 2.8 | 18.9 | -0.7 | -0.3 | -0.4 |

## 3. 서기 자세 (S2)

시작 자세 (첫 주기, deg): L hip roll -3.9, L hip yaw +3.0, L hip pitch +0.8, L knee pitch -0.3, L ankle pitch -5.7, L ankle roll -0.9, R hip roll -0.3, R hip yaw +3.3, R hip pitch -1.1, R knee pitch +0.0, R ankle pitch +8.1, R ankle roll -2.5

유지 구간 4.5~42.4 s (1895주기, 유지 시작 0.5 s 뒤부터). 목표−실제 = 서기 자세 − 엔코더 (드라이버 PD가 남긴 오차), τ = Kp·오차 − Kd·속도

| 관절 | 서기 목표° | 실제 평균° | 목표−실제 평균° | 표준편차° | PD 토크 평균 N·m | 좌우 합° (L+R) |
|---|---|---|---|---|---|---|
| L hip roll | 0.00 | 0.02 | -0.02 | 0.08 | -0.03 | -0.13 |
| L hip yaw | 0.00 | 0.21 | -0.21 | 0.09 | -0.38 | 0.20 |
| L hip pitch | 14.08 | 13.52 | 0.56 | 0.24 | 1.01 | -0.11 |
| L knee pitch | -22.92 | -22.85 | -0.07 | 0.57 | -0.14 | 0.36 |
| L ankle pitch | 8.84 | 10.02 | -1.18 | 1.43 | -1.48 | 0.40 |
| L ankle roll | 0.00 | -0.29 | 0.29 | 0.00 | 0.37 | -0.44 |
| R hip roll | 0.00 | -0.15 | 0.15 | 0.07 | 0.24 |  |
| R hip yaw | 0.00 | -0.02 | 0.02 | 0.01 | 0.02 |  |
| R hip pitch | -14.08 | -13.62 | -0.46 | 0.28 | -0.79 |  |
| R knee pitch | 22.92 | 23.21 | -0.29 | 0.55 | -0.52 |  |
| R ankle pitch | -8.84 | -9.62 | 0.78 | 1.18 | 0.98 |  |
| R ankle roll | 0.00 | -0.15 | 0.15 | 0.02 | 0.19 |  |


좌우 합: 오른쪽 관절은 왼쪽의 거울(부호 반대)이라 대칭이면 0. 최대 0.44°.

이동 끝 (서기 목표 도달 직후) 목표−실제°: L hip roll +0.3, L hip yaw -0.4, L hip pitch +0.9, L knee pitch -0.7, L ankle pitch +0.7, L ankle roll +0.3, R hip roll +0.3, R hip yaw -0.2, R hip pitch -0.8, R knee pitch +0.7, R ankle pitch -0.5, R ankle roll +0.1

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: 엔코더 응답 9861개가 npz 값과 정확히 일치 → t_npz = t_gui − 1729.423 s (차이 p5–p95 -3~+13 ms)


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| 0.01 | CLOSED_LOOP_CONTROL | 0 | 12개: R ankle pitch, L hip pitch, L knee pitch, R knee pitch, R hip pitch, R ankle roll, L hip yaw, R hip yaw, L hip roll, R hip roll, L ankle pitch, L ankle roll |
| 42.41 | IDLE | 0 | 11개: L hip pitch, L knee pitch, L hip yaw, R knee pitch, L hip roll, R hip pitch, L ankle pitch, R hip roll, R hip yaw, L ankle roll, R ankle roll |
| 42.53 | IDLE | 0 | 1개: R ankle pitch |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 10 | 0.39 | 0.68 | 1.39 | 11.94 | 0.0 | 0.14 | 0.35 |
| L hip yaw | 3 | 10 | 0.67 | 0.92 | 1.71 | 11.94 | 0.0 | 0.43 | 0.20 |
| L hip pitch | 5 | 10 | 1.86 | 2.31 | 2.87 | 11.94 | 0.0 | 0.86 | 0.70 |
| L knee pitch | 7 | 10 | 2.61 | 3.65 | 4.24 | 11.94 | 0.0 | -0.82 | -0.90 |
| L ankle pitch | 11 | 10 | 2.80 | 2.95 | 3.25 | 9.57 | 0.0 | 0.99 | 0.99 |
| L ankle roll | 13 | 10 | 0.40 | 0.60 | 0.79 | 9.57 | 0.0 | 0.72 | 0.28 |
| R hip roll | 2 | 10 | 0.52 | 0.75 | 1.95 | 11.94 | 0.0 | 0.30 | 0.19 |
| R hip yaw | 4 | 10 | 0.33 | 0.76 | 1.35 | 11.94 | 0.0 | 0.03 | 0.10 |
| R hip pitch | 6 | 10 | 2.05 | 2.75 | 3.48 | 11.94 | 0.0 | 0.84 | 0.70 |
| R knee pitch | 8 | 10 | 2.43 | 3.84 | 4.52 | 11.94 | 0.0 | -0.86 | -0.90 |
| R ankle pitch | 12 | 50 | 2.09 | 2.64 | 2.64 | 9.57 | 0.0 | -0.99 | -0.99 |
| R ankle roll | 14 | 10 | 0.32 | 0.72 | 0.99 | 9.57 | 0.0 | 0.49 | 0.21 |


버스 전압 (Vbus, 2 s마다 node별): 최소 24.26 V, 중앙 24.51 V, 최대 24.86 V, 표본 1038개

## 7. 멈추기 직전

마지막 2 s (0.2 s 간격 + 마지막 주기). 멈춘 이유: `stop requested`. 안전 정지를 일으킨 주기는 기록되지 않음 (기록 전에 멈춤).

| t s | 단계 | 기울기° | 앞 숙임° | 오른쪽° | 최대 |오차|° | 최대 |τ| N·m | 포화 관절 수 | 작업 ms | 명령 |
|---|---|---|---|---|---|---|---|---|---|
| 40.40 | 유지 | 22.7 | 22.7 | -0.7 | L ankle pitch 3 | L ankle pitch 3.5 | 0 | 8.9 | 0.00 0.00 0.00 |
| 40.60 | 유지 | 22.4 | 22.4 | -0.5 | L ankle pitch 3 | L ankle pitch 3.6 | 0 | 10.0 | 0.00 0.00 0.00 |
| 40.80 | 유지 | 21.9 | 21.8 | -0.6 | L ankle pitch 3 | L ankle pitch 3.7 | 0 | 9.7 | 0.00 0.00 0.00 |
| 41.00 | 유지 | 21.8 | 21.8 | -0.8 | L ankle pitch 3 | L ankle pitch 3.3 | 0 | 10.1 | 0.00 0.00 0.00 |
| 41.20 | 유지 | 22.0 | 22.0 | -0.6 | L ankle pitch 3 | L ankle pitch 3.3 | 0 | 8.8 | 0.00 0.00 0.00 |
| 41.40 | 유지 | 22.1 | 22.0 | -0.9 | L ankle pitch 3 | L ankle pitch 3.6 | 0 | 9.7 | 0.00 0.00 0.00 |
| 41.60 | 유지 | 21.7 | 21.7 | -0.3 | L ankle pitch 3 | L ankle pitch 3.3 | 0 | 9.9 | 0.00 0.00 0.00 |
| 41.80 | 유지 | 20.0 | 20.0 | -0.7 | L ankle pitch 3 | L ankle pitch 3.6 | 0 | 11.0 | 0.00 0.00 0.00 |
| 42.00 | 유지 | 19.0 | 19.0 | -1.0 | L ankle pitch 3 | L ankle pitch 3.4 | 0 | 8.1 | 0.00 0.00 0.00 |
| 42.20 | 유지 | 19.5 | 19.5 | -0.6 | L ankle pitch 3 | L ankle pitch 3.2 | 0 | 7.1 | 0.00 0.00 0.00 |
| 42.40 | 유지 | 19.1 | 19.1 | -0.6 | L ankle pitch 3 | L ankle pitch 3.7 | 0 | 8.0 | 0.00 0.00 0.00 |
| 42.40 | 유지 | 19.1 | 19.1 | -0.6 | L ankle pitch 3 | L ankle pitch 3.7 | 0 | 8.0 | 0.00 0.00 0.00 |

## 8. 이벤트·GUI 기록

events.txt
```
13:52:17.203 [npz -0.18 s] 시작 요청 (정책 real_clamp12, 앞으로 0.30 m/s, 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.6736, L hip yaw 부호 -1 영점 0.3561, L hip pitch 부호 -1 영점 3.9515, L knee pitch 부호 -1 영점 -4.4832, L ankle pitch 부호 -1 영점 1.5012, L ankle roll 부호 -1 영점 0.2597, R hip roll 부호 -1 영점 1.0917, R hip yaw 부호 -1 영점 1.2973, R hip pitch 부호 -1 영점 -3.4876, R knee pitch 부호 -1 
13:52:17.279 [npz -0.10 s] Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
13:52:21.458 [npz +4.08 s] 서기 자세 도달, 유지 중 (발이 바닥에 닿으면 '정책 켜기')
13:52:59.777 [npz +42.39 s] 멈춤 요청: 정책 보행 '멈춤' 버튼
13:52:59.989 [npz +42.60 s] 목표를 자른 주기 0 / 2121, 추종 오차 최대 2.8°, 버스 전압 최저 24.26 V (node 6)
13:52:59.990 [npz +42.61 s] 멈춤: 정책 보행 '멈춤' 버튼
13:53:00.842 [npz +43.46 s] Radxa 기록 → logs/policy_walk_20261130_135217_real_clamp12_12Nm/real_walk.npz (1629 KB) + real_walk_io.npz
```

gui_log.txt 중 경고·Radxa 줄
```
  1729.320 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261130_135217_real_clamp12_12Nm.npz', 'policy': 'real_clamp12', 'turn_policy': None, 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
  1771.820 [CAN] 모든 노드 IDLE 명령 (12개, 버스 2개)
  1771.834 [CAN] [Radxa] [bridge] 모두 힘 풀기 (정책 멈춤: 정책 보행 '멈춤' 버튼): IDLE 프레임 48개
  1771.954 [CAN] [Radxa] stopped: stop requested; log -> /home/radxa/motor_bridge/logs/real_walk_20261130_135217_real_clamp12_12Nm.npz
  1772.027 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'stopped', 'reason': "정책 보행 '멈춤' 버튼", 'log': '/home/radxa/motor_bridge/logs/real_walk_20261130_135217_real_clamp12_12Nm.npz', 'log_size': 1668654, 'io_log': '/home/radxa/motor_bridge/logs/real_walk_20261130_135217_real_clamp12_12Nm_io.npz', 'clamp_cycles': 0, 'sent': 2121, 'policy': 'real_clamp12', 'turn_policy': None, 'track_err_max_deg': 2.8}
```

## 그림

![overview.png](overview.png)
![joints.png](joints.png)
![torque.png](torque.png)
![last_seconds.png](last_seconds.png)
