# 정책 보행 기록 분석: policy_walk_20261130_135147_real_clamp12_12Nm

## 한눈에

- ⚠ 엔코더 정체 응답 27번 (정책 중 0.00 %). 5주기 연속이면 Radxa가 멈춤.
- ⚠ 정책 켜기 직전(발이 바닥에 닿은 서기 자세) IMU가 다리 기구학보다 앞 +11.6°, 오른쪽 +0.3° 기울어 있음 (학습 IMU 장착 기울기 ±2°). 수평계로 몸통 실제 기울기 확인 필요.
- ⚠ S2: 서기 자세 목표와 1° 넘게 차이: L knee pitch +1.1°, R hip pitch -1.4°, R knee pitch -1.2° (마찰 0.36 N·m ≈ 0.2°, 다리 무게 포함).
- ℹ 정책을 켜지 않은 기록입니다 (이동·유지만).
- ℹ 운영자·GUI 쪽에서 멈춤: 멈춤: 정책 보행 '멈춤' 버튼
- ℹ 엔코더 읽기가 8 ms 기다림 한도에 닿은 표본이 있습니다 (최대 8.5 ms).
- ℹ 유지(매단 상태) 중 몸통 기울기 앞 +10.2°, 오른쪽 -0.0°. 하네스 때문일 수도 있음. 바닥에 똑바로 세웠을 때도 2°를 넘으면 장착 기울기(학습 ±2°) 확인.
- ✓ 주기 최대 21.5 ms (30 ms 넘은 적 없음).

## 개요

- 폴더: `logs\policy_walk_20261130_135147_real_clamp12_12Nm`
- 파일: real_walk.npz, real_walk_io.npz, status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-11-30T13:51:47.952, 시작 명령: [0.3, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12 (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m (보낸 목표를 t_send·t_read 시각으로 맞춤 (568/568주기))
- 주기 568개, 11.4 s: 이동 4.0 s → 유지 7.4 s → 정책 0.0 s
- Radxa 멈춘 이유 (npz): `stop requested`
- GUI 이벤트: `멈춤: 정책 보행 '멈춤' 버튼`
- meta.json ↔ npz: 관절 순서 같음, 부호 차이 0, 영점 차이 0.00e+00 turn

## 1. 타이밍·통신

Radxa 루프 (npz): 주기 = 이웃한 주기 시작 간격, 작업 = 한 주기에서 읽기+정책+전송에 든 시간

| 단계 | 주기 수 | 주기 p50 ms | p99 | 최대 | >25 ms | >30 ms | >30 연속 | 작업 p50 ms | p99 | 최대 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동 | 199 | 20.00 | 20.57 | 21.48 | 0 | 0 | 0 | 9.95 | 12.14 | 13.34 |
| 유지 | 368 | 20.00 | 20.33 | 20.94 | 0 | 0 | 0 | 9.77 | 12.52 | 13.09 |


엔코더 정체 응답 (움직이는 중인데 값이 직전 주기와 완전히 같음 = 8 ms 안에 새 응답 못 받음, 지난 값 사용)

정체 응답이 있는 주기 26개, 그중 6개 넘는 관절이 한꺼번에 정체 (읽기를 통째로 놓침, 보통 Radxa 쪽 지연) 0개

| 관절 | node | 이동 | 유지 | 정책 | 연속 최대 |
|---|---|---|---|---|---|
| L hip roll | 1 | 0 | 3 | 0 | 1 |
| L hip yaw | 3 | 1 | 1 | 0 | 1 |
| L hip pitch | 5 | 0 | 1 | 0 | 1 |
| L knee pitch | 7 | 0 | 2 | 0 | 1 |
| L ankle pitch | 11 | 0 | 1 | 0 | 1 |
| L ankle roll | 13 | 0 | 1 | 0 | 1 |
| R hip roll | 2 | 1 | 1 | 0 | 1 |
| R hip yaw | 4 | 0 | 2 | 0 | 1 |
| R knee pitch | 8 | 1 | 0 | 0 | 1 |
| R ankle pitch | 12 | 2 | 0 | 0 | 1 |
| R ankle roll | 14 | 2 | 8 | 0 | 2 |


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 40 | 6.38 | 7.76 | 7.79 | 2.95 | 5.46 | 5.50 | 0 |
| 유지 | 73 | 6.17 | 8.45 | 8.53 | 2.80 | 5.66 | 5.80 | 0 |

## 2. IMU

| 단계 | 기울기 평균° | p95 | 최대 | 앞 숙임 평균° | 오른쪽 기울기 평균° | 중력 평균 (x y z) | 자이로 평균 °/s (x y z) | |자이로| p99 °/s |
|---|---|---|---|---|---|---|---|---|
| 이동 | 1.9 | 4.9 | 5.4 | 1.5 | 0.2 | 0.025 -0.003 -0.999 | -0.076 1.664 -1.183 | 1.0 3.8 4.0 |
| 유지 | 10.2 | 16.0 | 16.1 | 10.2 | -0.0 | 0.176 0.000 -0.982 | -0.037 1.002 -1.126 | 1.2 16.7 4.4 |


쿼터니언 크기 1.0000~1.0000. 앞으로 숙이면 중력 x > 0, 오른쪽으로 기울면 중력 y < 0 (절차서 4절). 이동·유지는 매단 상태라 몸통이 하네스에 따라 기울 수 있음.


자이로 ↔ 쿼터니언 변화 (같은 축이면 상관·기울기 > 0; 걸을 때는 표본 시각 차이로 0.7–0.9도 정상. 축 혼동·부호 오류 점검용)

| 축 | 쿼터니언 각속도 표준편차 rad/s | 상관 | 기울기 (자이로/쿼터니언) |
|---|---|---|---|
| x | 0.013 | 움직임 작음 | – |
| y | 0.096 | 0.963 | 0.87 |
| z | 0.018 | 움직임 작음 | – |


IMU ↔ 다리 기구학: 디딤발 발바닥이 바닥에 평평하다고 보고 관절 각(MJCF)으로 계산한 몸통 기울기와 IMU를 비교. 서기 자세는 hip+knee+ankle pitch 합이 0이라 발이 평평하면 몸통이 수직. 차이가 일정하면 IMU 장착(또는 가속도계) 기울기, 영점 오차 합, 발이 평평하지 않음(하네스가 몸통을 당김) 중 하나. 발이 바닥에 닿아 체중이 실렸을 때만 의미.

| 구간 | IMU 앞° | 기구학 앞° | 차이° | IMU 오른쪽° | 기구학 오른쪽° | 차이° |
|---|---|---|---|---|---|---|
| 유지 마지막 3 s (정책 켜기 직전) | 9.6 | -2.0 | 11.6 | -0.0 | -0.3 | 0.3 |

## 3. 서기 자세 (S2)

시작 자세 (첫 주기, deg): L hip roll +0.0, L hip yaw +0.0, L hip pitch +7.7, L knee pitch -22.7, L ankle pitch +0.0, L ankle roll -0.2, R hip roll -0.3, R hip yaw -1.0, R hip pitch -6.1, R knee pitch +23.1, R ankle pitch +0.0, R ankle roll -0.2

유지 구간 4.5~11.3 s (342주기, 유지 시작 0.5 s 뒤부터). 목표−실제 = 서기 자세 − 엔코더 (드라이버 PD가 남긴 오차), τ = Kp·오차 − Kd·속도

| 관절 | 서기 목표° | 실제 평균° | 목표−실제 평균° | 표준편차° | PD 토크 평균 N·m | 좌우 합° (L+R) |
|---|---|---|---|---|---|---|
| L hip roll | 0.00 | 0.14 | -0.14 | 0.10 | -0.28 | -0.16 |
| L hip yaw | 0.00 | 0.02 | -0.02 | 0.01 | -0.05 | -0.14 |
| L hip pitch | 14.08 | 13.17 | 0.91 | 0.13 | 1.59 | 0.47 |
| L knee pitch | -22.92 | -23.97 | 1.05 | 0.48 | 1.84 | 0.19 |
| L ankle pitch | 8.84 | 9.03 | -0.19 | 0.86 | -0.27 | 0.28 |
| L ankle roll | 0.00 | -0.16 | 0.16 | 0.01 | 0.20 | -0.32 |
| R hip roll | 0.00 | -0.29 | 0.29 | 0.01 | 0.53 |  |
| R hip yaw | 0.00 | -0.16 | 0.16 | 0.10 | 0.28 |  |
| R hip pitch | -14.08 | -12.70 | -1.38 | 0.24 | -2.42 |  |
| R knee pitch | 22.92 | 24.16 | -1.24 | 0.45 | -2.19 |  |
| R ankle pitch | -8.84 | -8.75 | -0.08 | 0.83 | -0.09 |  |
| R ankle roll | 0.00 | -0.16 | 0.16 | 0.01 | 0.20 |  |


좌우 합: 오른쪽 관절은 왼쪽의 거울(부호 반대)이라 대칭이면 0. 최대 0.47°.

이동 끝 (서기 목표 도달 직후) 목표−실제°: L hip roll -0.1, L hip yaw -0.0, L hip pitch +1.4, L knee pitch +1.0, L ankle pitch +1.5, L ankle roll +0.2, R hip roll +0.3, R hip yaw +0.3, R hip pitch -2.1, R knee pitch -1.1, R ankle pitch -1.8, R ankle roll +0.2

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: 엔코더 응답 4582개가 npz 값과 정확히 일치 → t_npz = t_gui − 1700.190 s (차이 p5–p95 -3~+7 ms)


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| 0.04 | CLOSED_LOOP_CONTROL | 0 | 12개: R ankle pitch, L hip pitch, L knee pitch, L hip yaw, R knee pitch, R hip pitch, R ankle roll, L hip roll, L ankle pitch, R hip roll, R hip yaw, L ankle roll |
| 11.36 | IDLE | 0 | 11개: L hip roll, L hip yaw, L hip pitch, R hip pitch, L knee pitch, R knee pitch, R ankle pitch, R ankle roll, L ankle pitch, R hip roll, R hip yaw |
| 11.46 | IDLE | 0 | 1개: L ankle roll |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 10 | 0.54 | 0.70 | 1.63 | 11.94 | 0.0 | 0.21 | 0.26 |
| L hip yaw | 3 | 10 | 0.25 | 0.38 | 1.10 | 11.94 | 0.0 | -0.01 | -0.03 |
| L hip pitch | 5 | 10 | 2.22 | 2.44 | 3.00 | 11.94 | 0.0 | 0.93 | 0.50 |
| L knee pitch | 7 | 10 | 3.33 | 3.70 | 4.34 | 11.94 | 0.0 | -0.93 | -0.91 |
| L ankle pitch | 11 | 10 | 1.46 | 2.17 | 1.71 | 9.57 | 0.0 | 1.00 | 0.98 |
| L ankle roll | 13 | 10 | 0.29 | 0.65 | 0.58 | 9.57 | 0.0 | 0.35 | 0.09 |
| R hip roll | 2 | 10 | 0.66 | 0.76 | 1.44 | 11.94 | 0.0 | 0.52 | 0.14 |
| R hip yaw | 4 | 10 | 0.60 | 0.68 | 1.62 | 11.94 | 0.0 | 0.27 | 0.12 |
| R hip pitch | 6 | 10 | 3.22 | 3.52 | 3.84 | 11.94 | 0.0 | 0.94 | 0.79 |
| R knee pitch | 8 | 10 | 3.66 | 3.97 | 5.48 | 11.94 | 0.0 | -0.94 | -0.90 |
| R ankle pitch | 12 | 50 | 1.64 | 2.23 | 2.09 | 9.57 | 0.0 | -0.97 | -0.97 |
| R ankle roll | 14 | 10 | 0.25 | 0.29 | 0.67 | 9.57 | 0.0 | 0.33 | 0.04 |


버스 전압 (Vbus, 2 s마다 node별): 최소 24.20 V, 중앙 24.52 V, 최대 24.74 V, 표본 290개

## 7. 멈추기 직전

마지막 2 s (0.2 s 간격 + 마지막 주기). 멈춘 이유: `stop requested`. 안전 정지를 일으킨 주기는 기록되지 않음 (기록 전에 멈춤).

| t s | 단계 | 기울기° | 앞 숙임° | 오른쪽° | 최대 |오차|° | 최대 |τ| N·m | 포화 관절 수 | 작업 ms | 명령 |
|---|---|---|---|---|---|---|---|---|---|
| 9.36 | 유지 | 12.2 | 12.2 | 0.0 | R hip pitch 1 | L knee pitch 2.0 | 0 | 13.1 | 0.00 0.00 0.00 |
| 9.56 | 유지 | 10.8 | 10.8 | -0.1 | R hip pitch 1 | R hip pitch 2.4 | 0 | 10.5 | 0.00 0.00 0.00 |
| 9.76 | 유지 | 9.1 | 9.1 | -0.1 | R hip pitch 1 | R knee pitch 2.6 | 0 | 10.5 | 0.00 0.00 0.00 |
| 9.96 | 유지 | 6.3 | 6.3 | -0.1 | R knee pitch 2 | L knee pitch 3.8 | 0 | 10.0 | 0.00 0.00 0.00 |
| 10.16 | 유지 | 4.4 | 4.4 | -0.0 | R knee pitch 2 | R knee pitch 4.2 | 0 | 10.7 | 0.00 0.00 0.00 |
| 10.36 | 유지 | 3.5 | 3.5 | 0.0 | R knee pitch 2 | L knee pitch 3.7 | 0 | 10.5 | 0.00 0.00 0.00 |
| 10.56 | 유지 | 2.6 | 2.6 | 0.0 | R knee pitch 2 | L knee pitch 4.3 | 0 | 9.4 | 0.00 0.00 0.00 |
| 10.76 | 유지 | 3.3 | 3.3 | 0.1 | R knee pitch 2 | R knee pitch 4.1 | 0 | 12.0 | 0.00 0.00 0.00 |
| 10.96 | 유지 | 5.9 | 5.9 | -0.0 | R knee pitch 2 | R knee pitch 3.8 | 0 | 9.2 | 0.00 0.00 0.00 |
| 11.16 | 유지 | 9.3 | 9.3 | 0.1 | R knee pitch 2 | L knee pitch 2.8 | 0 | 8.4 | 0.00 0.00 0.00 |
| 11.34 | 유지 | 12.9 | 12.9 | 0.3 | R knee pitch 2 | R hip pitch 2.8 | 0 | 10.1 | 0.00 0.00 0.00 |

## 8. 이벤트·GUI 기록

events.txt
```
13:51:47.956 [npz -0.19 s] 시작 요청 (정책 real_clamp12, 앞으로 0.30 m/s, 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.6736, L hip yaw 부호 -1 영점 0.3561, L hip pitch 부호 -1 영점 3.9515, L knee pitch 부호 -1 영점 -4.4832, L ankle pitch 부호 -1 영점 1.5012, L ankle roll 부호 -1 영점 0.2597, R hip roll 부호 -1 영점 1.0917, R hip yaw 부호 -1 영점 1.2973, R hip pitch 부호 -1 영점 -3.4876, R knee pitch 부호 -1 
13:51:48.034 [npz -0.11 s] Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
13:51:52.220 [npz +4.07 s] 서기 자세 도달, 유지 중 (발이 바닥에 닿으면 '정책 켜기')
13:51:59.501 [npz +11.35 s] 멈춤 요청: 정책 보행 '멈춤' 버튼
13:51:59.601 [npz +11.45 s] 목표를 자른 주기 0 / 569, 추종 오차 최대 2.2°, 버스 전압 최저 24.20 V (node 6)
13:51:59.602 [npz +11.45 s] 멈춤: 정책 보행 '멈춤' 버튼
13:52:00.441 [npz +12.28 s] Radxa 기록 → logs/policy_walk_20261130_135147_real_clamp12_12Nm/real_walk.npz (440 KB) + real_walk_io.npz
```

gui_log.txt 중 경고·Radxa 줄
```
  1700.075 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261130_135147_real_clamp12_12Nm.npz', 'policy': 'real_clamp12', 'turn_policy': None, 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
  1711.545 [CAN] 모든 노드 IDLE 명령 (12개, 버스 2개)
  1711.568 [CAN] [Radxa] [bridge] 모두 힘 풀기 (정책 멈춤: 정책 보행 '멈춤' 버튼): IDLE 프레임 48개
  1711.603 [CAN] [Radxa] stopped: stop requested; log -> /home/radxa/motor_bridge/logs/real_walk_20261130_135147_real_clamp12_12Nm.npz
  1711.635 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'stopped', 'reason': "정책 보행 '멈춤' 버튼", 'log': '/home/radxa/motor_bridge/logs/real_walk_20261130_135147_real_clamp12_12Nm.npz', 'log_size': 451102, 'io_log': '/home/radxa/motor_bridge/logs/real_walk_20261130_135147_real_clamp12_12Nm_io.npz', 'clamp_cycles': 0, 'sent': 569, 'policy': 'real_clamp12', 'turn_policy': None, 'track_err_max_deg': 2.2}
```

## 그림

![overview.png](overview.png)
![joints.png](joints.png)
![torque.png](torque.png)
![last_seconds.png](last_seconds.png)
