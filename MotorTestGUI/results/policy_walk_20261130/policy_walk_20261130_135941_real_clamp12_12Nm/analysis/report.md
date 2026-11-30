# 정책 보행 기록 분석: policy_walk_20261130_135941_real_clamp12_12Nm

## 한눈에

- ⚠ 정책 켜기 직전(발이 바닥에 닿은 서기 자세) IMU가 다리 기구학보다 앞 -11.2°, 오른쪽 +1.4° 기울어 있음 (학습 IMU 장착 기울기 ±2°). 수평계로 몸통 실제 기울기 확인 필요.
- ℹ 정책을 켜지 않은 기록입니다 (이동·유지만).
- ℹ 운영자·GUI 쪽에서 멈춤: 멈춤: 정책 보행 '멈춤' 버튼
- ℹ 엔코더 정체 응답 72번 (정책 중 0.00 %). 5주기 연속이면 Radxa가 멈춤.
- ℹ 엔코더 읽기가 8 ms 기다림 한도에 닿은 표본이 있습니다 (최대 8.5 ms).
- ℹ 유지(매단 상태) 중 몸통 기울기 앞 -6.2°, 오른쪽 +1.1°. 하네스 때문일 수도 있음. 바닥에 똑바로 세웠을 때도 2°를 넘으면 장착 기울기(학습 ±2°) 확인.
- ✓ 주기 최대 21.7 ms (30 ms 넘은 적 없음).
- ✓ S2: 유지 중 모든 관절이 서기 목표 1° 안 (최대 0.45°).

## 개요

- 폴더: `logs\policy_walk_20261130_135941_real_clamp12_12Nm`
- 파일: real_walk.npz, real_walk_io.npz, status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-11-30T13:59:41.670, 시작 명령: [0.3, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12 (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m (보낸 목표를 t_send·t_read 시각으로 맞춤 (1367/1367주기))
- 주기 1367개, 27.3 s: 이동 4.0 s → 유지 23.3 s → 정책 0.0 s
- Radxa 멈춘 이유 (npz): `stop requested`
- GUI 이벤트: `멈춤: 정책 보행 '멈춤' 버튼`
- meta.json ↔ npz: 관절 순서 같음, 부호 차이 0, 영점 차이 0.00e+00 turn

## 1. 타이밍·통신

Radxa 루프 (npz): 주기 = 이웃한 주기 시작 간격, 작업 = 한 주기에서 읽기+정책+전송에 든 시간

| 단계 | 주기 수 | 주기 p50 ms | p99 | 최대 | >25 ms | >30 ms | >30 연속 | 작업 p50 ms | p99 | 최대 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동 | 199 | 20.01 | 20.39 | 20.91 | 0 | 0 | 0 | 8.84 | 13.74 | 15.67 |
| 유지 | 1167 | 20.00 | 20.56 | 21.66 | 0 | 0 | 0 | 8.07 | 12.77 | 16.11 |


엔코더 정체 응답 (움직이는 중인데 값이 직전 주기와 완전히 같음 = 8 ms 안에 새 응답 못 받음, 지난 값 사용)

정체 응답이 있는 주기 70개, 그중 6개 넘는 관절이 한꺼번에 정체 (읽기를 통째로 놓침, 보통 Radxa 쪽 지연) 0개

| 관절 | node | 이동 | 유지 | 정책 | 연속 최대 |
|---|---|---|---|---|---|
| L hip roll | 1 | 2 | 3 | 0 | 1 |
| L hip yaw | 3 | 0 | 10 | 0 | 1 |
| L hip pitch | 5 | 1 | 1 | 0 | 1 |
| L knee pitch | 7 | 0 | 13 | 0 | 1 |
| L ankle pitch | 11 | 0 | 2 | 0 | 1 |
| L ankle roll | 13 | 0 | 10 | 0 | 1 |
| R hip roll | 2 | 0 | 9 | 0 | 1 |
| R hip yaw | 4 | 0 | 4 | 0 | 1 |
| R hip pitch | 6 | 0 | 2 | 0 | 1 |
| R knee pitch | 8 | 0 | 4 | 0 | 2 |
| R ankle pitch | 12 | 0 | 5 | 0 | 1 |
| R ankle roll | 14 | 1 | 5 | 0 | 1 |


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 40 | 5.06 | 7.90 | 8.49 | 3.05 | 6.74 | 7.40 | 0 |
| 유지 | 230 | 5.41 | 7.43 | 7.82 | 3.20 | 7.14 | 9.70 | 0 |

## 2. IMU

| 단계 | 기울기 평균° | p95 | 최대 | 앞 숙임 평균° | 오른쪽 기울기 평균° | 중력 평균 (x y z) | 자이로 평균 °/s (x y z) | |자이로| p99 °/s |
|---|---|---|---|---|---|---|---|---|
| 이동 | 2.5 | 3.8 | 4.0 | -2.3 | 1.0 | -0.040 -0.018 -0.999 | 0.227 -0.340 -1.199 | 3.5 7.3 11.2 |
| 유지 | 6.6 | 16.8 | 18.1 | -6.2 | 1.1 | -0.108 -0.019 -0.990 | -0.061 -0.588 -1.059 | 16.4 13.1 28.3 |


쿼터니언 크기 1.0000~1.0000. 앞으로 숙이면 중력 x > 0, 오른쪽으로 기울면 중력 y < 0 (절차서 4절). 이동·유지는 매단 상태라 몸통이 하네스에 따라 기울 수 있음.


자이로 ↔ 쿼터니언 변화 (같은 축이면 상관·기울기 > 0; 걸을 때는 표본 시각 차이로 0.7–0.9도 정상. 축 혼동·부호 오류 점검용)

| 축 | 쿼터니언 각속도 표준편차 rad/s | 상관 | 기울기 (자이로/쿼터니언) |
|---|---|---|---|
| x | 0.061 | 0.867 | 0.85 |
| y | 0.072 | 0.851 | 0.75 |
| z | 0.099 | 0.980 | 0.96 |


IMU ↔ 다리 기구학: 디딤발 발바닥이 바닥에 평평하다고 보고 관절 각(MJCF)으로 계산한 몸통 기울기와 IMU를 비교. 서기 자세는 hip+knee+ankle pitch 합이 0이라 발이 평평하면 몸통이 수직. 차이가 일정하면 IMU 장착(또는 가속도계) 기울기, 영점 오차 합, 발이 평평하지 않음(하네스가 몸통을 당김) 중 하나. 발이 바닥에 닿아 체중이 실렸을 때만 의미.

| 구간 | IMU 앞° | 기구학 앞° | 차이° | IMU 오른쪽° | 기구학 오른쪽° | 차이° |
|---|---|---|---|---|---|---|
| 유지 마지막 3 s (정책 켜기 직전) | -15.0 | -3.7 | -11.2 | 1.3 | -0.1 | 1.4 |

## 3. 서기 자세 (S2)

시작 자세 (첫 주기, deg): L hip roll +0.0, L hip yaw +3.0, L hip pitch -1.3, L knee pitch -1.9, L ankle pitch +6.6, L ankle roll +3.8, R hip roll -1.3, R hip yaw +1.3, R hip pitch +0.5, R knee pitch -0.3, R ankle pitch -6.0, R ankle roll -5.3

유지 구간 4.5~27.3 s (1141주기, 유지 시작 0.5 s 뒤부터). 목표−실제 = 서기 자세 − 엔코더 (드라이버 PD가 남긴 오차), τ = Kp·오차 − Kd·속도

| 관절 | 서기 목표° | 실제 평균° | 목표−실제 평균° | 표준편차° | PD 토크 평균 N·m | 좌우 합° (L+R) |
|---|---|---|---|---|---|---|
| L hip roll | 0.00 | 0.07 | -0.07 | 0.08 | -0.13 | -0.06 |
| L hip yaw | 0.00 | 0.09 | -0.09 | 0.10 | -0.17 | 0.05 |
| L hip pitch | 14.08 | 13.91 | 0.18 | 0.21 | 0.31 | -0.11 |
| L knee pitch | -22.92 | -23.16 | 0.24 | 0.60 | 0.45 | 0.21 |
| L ankle pitch | 8.84 | 9.03 | -0.20 | 0.51 | -0.26 | 0.48 |
| L ankle roll | 0.00 | 0.02 | -0.02 | 0.06 | -0.03 | -0.12 |
| R hip roll | 0.00 | -0.13 | 0.13 | 0.07 | 0.23 |  |
| R hip yaw | 0.00 | -0.04 | 0.04 | 0.04 | 0.04 |  |
| R hip pitch | -14.08 | -14.01 | -0.07 | 0.29 | -0.13 |  |
| R knee pitch | 22.92 | 23.37 | -0.45 | 0.77 | -0.80 |  |
| R ankle pitch | -8.84 | -8.55 | -0.29 | 0.65 | -0.36 |  |
| R ankle roll | 0.00 | -0.14 | 0.14 | 0.00 | 0.18 |  |


좌우 합: 오른쪽 관절은 왼쪽의 거울(부호 반대)이라 대칭이면 0. 최대 0.48°.

이동 끝 (서기 목표 도달 직후) 목표−실제°: L hip roll +0.0, L hip yaw -0.5, L hip pitch +0.7, L knee pitch -0.9, L ankle pitch +0.2, L ankle roll -0.6, R hip roll +0.4, R hip yaw -0.2, R hip pitch -0.8, R knee pitch +0.8, R ankle pitch -0.3, R ankle roll +0.1

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: 엔코더 응답 8419개가 npz 값과 정확히 일치 → t_npz = t_gui − 2173.911 s (차이 p5–p95 -3~+25 ms)


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| -0.00 | CLOSED_LOOP_CONTROL | 0 | 12개: L hip pitch, L knee pitch, R knee pitch, L hip yaw, R hip roll, R hip yaw, R hip pitch, L ankle pitch, R ankle roll, L hip roll, L ankle roll, R ankle pitch |
| 27.38 | IDLE | 0 | 12개: R ankle pitch, L hip pitch, L knee pitch, L hip yaw, R knee pitch, R hip pitch, L ankle pitch, R ankle roll, R hip yaw, R hip roll, L hip roll, L ankle roll |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 10 | 0.36 | 0.62 | 1.20 | 11.94 | 0.0 | 0.11 | 0.16 |
| L hip yaw | 3 | 10 | 0.62 | 0.95 | 1.30 | 11.94 | 0.0 | 0.28 | 0.34 |
| L hip pitch | 5 | 10 | 0.98 | 1.54 | 2.77 | 11.94 | 0.0 | 0.59 | 0.62 |
| L knee pitch | 7 | 10 | 2.20 | 2.85 | 3.12 | 11.94 | 0.0 | -0.87 | -0.91 |
| L ankle pitch | 11 | 10 | 1.16 | 1.61 | 1.57 | 9.57 | 0.0 | 0.94 | 0.94 |
| L ankle roll | 13 | 10 | 0.44 | 0.79 | 0.95 | 9.57 | 0.0 | 0.49 | 0.56 |
| R hip roll | 2 | 10 | 0.57 | 0.78 | 1.70 | 11.94 | 0.0 | 0.28 | 0.20 |
| R hip yaw | 4 | 10 | 0.48 | 0.82 | 1.63 | 11.94 | 0.0 | 0.10 | 0.24 |
| R hip pitch | 6 | 10 | 1.09 | 1.96 | 2.09 | 11.94 | 0.0 | 0.62 | 0.76 |
| R knee pitch | 8 | 10 | 3.61 | 3.85 | 4.37 | 11.94 | 0.0 | -0.95 | -0.95 |
| R ankle pitch | 12 | 48 | 2.04 | 2.39 | 2.55 | 9.57 | 0.0 | -0.95 | -0.96 |
| R ankle roll | 14 | 10 | 0.44 | 0.76 | 0.80 | 9.57 | 0.0 | 0.58 | 0.52 |


버스 전압 (Vbus, 2 s마다 node별): 최소 24.20 V, 중앙 24.49 V, 최대 24.69 V, 표본 651개

## 7. 멈추기 직전

마지막 2 s (0.2 s 간격 + 마지막 주기). 멈춘 이유: `stop requested`. 안전 정지를 일으킨 주기는 기록되지 않음 (기록 전에 멈춤).

| t s | 단계 | 기울기° | 앞 숙임° | 오른쪽° | 최대 |오차|° | 최대 |τ| N·m | 포화 관절 수 | 작업 ms | 명령 |
|---|---|---|---|---|---|---|---|---|---|
| 25.32 | 유지 | 12.8 | -12.8 | 1.2 | R ankle pitch 2 | R knee pitch 2.1 | 0 | 8.0 | 0.00 0.00 0.00 |
| 25.52 | 유지 | 14.8 | -14.7 | 1.3 | R ankle pitch 2 | R ankle pitch 2.8 | 0 | 6.8 | 0.00 0.00 0.00 |
| 25.72 | 유지 | 15.4 | -15.4 | 1.0 | R ankle pitch 2 | R knee pitch 3.1 | 0 | 7.4 | 0.00 0.00 0.00 |
| 25.92 | 유지 | 17.1 | -17.0 | 1.9 | R ankle pitch 2 | R knee pitch 4.3 | 0 | 8.0 | 0.00 0.00 0.00 |
| 26.12 | 유지 | 16.8 | -16.8 | 1.3 | R ankle pitch 2 | R knee pitch 3.9 | 0 | 7.1 | 0.00 0.00 0.00 |
| 26.32 | 유지 | 16.8 | -16.8 | 1.5 | R ankle pitch 2 | R knee pitch 3.9 | 0 | 8.2 | 0.00 0.00 0.00 |
| 26.52 | 유지 | 18.1 | -18.0 | 1.4 | R ankle pitch 2 | R knee pitch 3.9 | 0 | 6.3 | 0.00 0.00 0.00 |
| 26.72 | 유지 | 17.7 | -17.6 | 1.3 | R ankle pitch 2 | R knee pitch 3.9 | 0 | 8.5 | 0.00 0.00 0.00 |
| 26.92 | 유지 | 17.9 | -17.8 | 1.4 | R ankle pitch 2 | R knee pitch 3.9 | 0 | 7.0 | 0.00 0.00 0.00 |
| 27.12 | 유지 | 17.0 | -16.9 | 1.3 | R ankle pitch 2 | R knee pitch 3.7 | 0 | 7.8 | 0.00 0.00 0.00 |
| 27.32 | 유지 | 17.0 | -17.0 | 1.4 | R ankle pitch 2 | R knee pitch 3.7 | 0 | 7.1 | 0.00 0.00 0.00 |
| 27.32 | 유지 | 17.0 | -17.0 | 1.4 | R ankle pitch 2 | R knee pitch 3.7 | 0 | 7.1 | 0.00 0.00 0.00 |

## 8. 이벤트·GUI 기록

events.txt
```
13:59:41.673 [npz -0.20 s] 시작 요청 (정책 real_clamp12, 앞으로 0.30 m/s, 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.6736, L hip yaw 부호 -1 영점 0.3561, L hip pitch 부호 -1 영점 3.9515, L knee pitch 부호 -1 영점 -4.4832, L ankle pitch 부호 -1 영점 2.5012, L ankle roll 부호 -1 영점 0.2597, R hip roll 부호 -1 영점 1.0917, R hip yaw 부호 -1 영점 1.2973, R hip pitch 부호 -1 영점 -3.4876, R knee pitch 부호 -1 
13:59:41.757 [npz -0.12 s] Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
13:59:43.102 [npz +1.23 s] 앞으로 걷는 속도 0.35 m/s
13:59:43.242 [npz +1.37 s] 앞으로 걷는 속도 0.40 m/s
13:59:45.960 [npz +4.07 s] 서기 자세 도달, 유지 중 (발이 바닥에 닿으면 '정책 켜기')
14:00:09.207 [npz +27.33 s] 멈춤 요청: 정책 보행 '멈춤' 버튼
14:00:09.346 [npz +27.47 s] 목표를 자른 주기 0 / 1368, 추종 오차 최대 2.1°, 버스 전압 최저 24.20 V (node 6)
14:00:09.346 [npz +27.47 s] 멈춤: 정책 보행 '멈춤' 버튼
14:00:10.191 [npz +28.32 s] Radxa 기록 → logs/policy_walk_20261130_135941_real_clamp12_12Nm/real_walk.npz (1052 KB) + real_walk_io.npz
```

gui_log.txt 중 경고·Radxa 줄
```
  2173.794 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261130_135941_real_clamp12_12Nm.npz', 'policy': 'real_clamp12', 'turn_policy': None, 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
  2201.246 [CAN] 모든 노드 IDLE 명령 (12개, 버스 2개)
  2201.262 [CAN] [Radxa] [bridge] 모두 힘 풀기 (정책 멈춤: 정책 보행 '멈춤' 버튼): IDLE 프레임 48개
  2201.327 [CAN] [Radxa] stopped: stop requested; log -> /home/radxa/motor_bridge/logs/real_walk_20261130_135941_real_clamp12_12Nm.npz
  2201.383 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'stopped', 'reason': "정책 보행 '멈춤' 버튼", 'log': '/home/radxa/motor_bridge/logs/real_walk_20261130_135941_real_clamp12_12Nm.npz', 'log_size': 1077518, 'io_log': '/home/radxa/motor_bridge/logs/real_walk_20261130_135941_real_clamp12_12Nm_io.npz', 'clamp_cycles': 0, 'sent': 1368, 'policy': 'real_clamp12', 'turn_policy': None, 'track_err_max_deg': 2.1}
```

## 그림

![overview.png](overview.png)
![joints.png](joints.png)
![torque.png](torque.png)
![last_seconds.png](last_seconds.png)
