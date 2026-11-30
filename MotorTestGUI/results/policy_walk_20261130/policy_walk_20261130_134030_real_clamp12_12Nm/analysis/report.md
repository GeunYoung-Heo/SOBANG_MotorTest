# 정책 보행 기록 분석: policy_walk_20261130_134030_real_clamp12_12Nm

## 한눈에

- ⚠ 주기가 30 ms를 넘은 곳 1번 (최대 31.9 ms, 연속 최대 1번). 절차서 공통 중단 기준은 '30 ms 이상이 이어짐'.
- ⚠ 엔코더 정체 응답 945번 (정책 중 0.00 %). 5주기 연속이면 Radxa가 멈춤.
- ⚠ 정책 켜기 직전(발이 바닥에 닿은 서기 자세) IMU가 다리 기구학보다 앞 +2.1°, 오른쪽 +0.1° 기울어 있음 (학습 IMU 장착 기울기 ±2°). 수평계로 몸통 실제 기울기 확인 필요.
- ⚠ S2: 서기 자세 목표와 1° 넘게 차이: L ankle pitch +2.1°, R knee pitch -1.7° (마찰 0.36 N·m ≈ 0.2°, 다리 무게 포함).
- ℹ 정책을 켜지 않은 기록입니다 (이동·유지만).
- ℹ 운영자·GUI 쪽에서 멈춤: 멈춤: 정책 보행 '멈춤' 버튼
- ℹ 엔코더 읽기가 8 ms 기다림 한도에 닿은 표본이 있습니다 (최대 9.4 ms).

## 개요

- 폴더: `logs\policy_walk_20261130_134030_real_clamp12_12Nm`
- 파일: real_walk.npz, real_walk_io.npz, status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-11-30T13:40:30.129, 시작 명령: [0.4, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12 (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m (보낸 목표 10919행 중 1번째부터 npz 10918주기와 맞춤)
- 주기 10918개, 218.4 s: 이동 4.0 s → 유지 214.4 s → 정책 0.0 s
- Radxa 멈춘 이유 (npz): `stop requested`
- GUI 이벤트: `멈춤: 정책 보행 '멈춤' 버튼`
- meta.json ↔ npz: 관절 순서 같음, 부호 차이 0, 영점 차이 0.00e+00 turn

## 1. 타이밍·통신

Radxa 루프 (npz): 주기 = 이웃한 주기 시작 간격, 작업 = 한 주기에서 읽기+정책+전송에 든 시간

| 단계 | 주기 수 | 주기 p50 ms | p99 | 최대 | >25 ms | >30 ms | >30 연속 | 작업 p50 ms | p99 | 최대 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동 | 199 | 20.00 | 20.42 | 20.87 | 0 | 0 | 0 | 8.31 | 11.40 | 11.72 |
| 유지 | 10718 | 20.00 | 20.81 | 31.92 | 3 | 1 | 1 | 8.50 | 13.20 | 26.27 |


엔코더 정체 응답 (움직이는 중인데 값이 직전 주기와 완전히 같음 = 8 ms 안에 새 응답 못 받음, 지난 값 사용)

정체 응답이 있는 주기 824개, 그중 6개 넘는 관절이 한꺼번에 정체 (읽기를 통째로 놓침, 보통 Radxa 쪽 지연) 2개

| 관절 | node | 이동 | 유지 | 정책 | 연속 최대 |
|---|---|---|---|---|---|
| L hip roll | 1 | 0 | 58 | 0 | 1 |
| L hip yaw | 3 | 0 | 60 | 0 | 1 |
| L hip pitch | 5 | 0 | 71 | 0 | 2 |
| L knee pitch | 7 | 0 | 60 | 0 | 1 |
| L ankle pitch | 11 | 0 | 75 | 0 | 1 |
| L ankle roll | 13 | 1 | 94 | 0 | 1 |
| R hip roll | 2 | 0 | 56 | 0 | 1 |
| R hip yaw | 4 | 0 | 56 | 0 | 1 |
| R hip pitch | 6 | 0 | 58 | 0 | 2 |
| R knee pitch | 8 | 0 | 70 | 0 | 1 |
| R ankle pitch | 12 | 1 | 114 | 0 | 2 |
| R ankle roll | 14 | 0 | 171 | 0 | 2 |


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 40 | 5.46 | 6.51 | 6.55 | 2.65 | 5.69 | 6.00 | 0 |
| 유지 | 2112 | 5.78 | 8.30 | 9.44 | 3.10 | 6.90 | 13.20 | 1 |

## 2. IMU

| 단계 | 기울기 평균° | p95 | 최대 | 앞 숙임 평균° | 오른쪽 기울기 평균° | 중력 평균 (x y z) | 자이로 평균 °/s (x y z) | |자이로| p99 °/s |
|---|---|---|---|---|---|---|---|---|
| 이동 | 2.2 | 3.2 | 3.5 | -1.9 | -0.9 | -0.034 0.015 -0.999 | -0.398 -0.210 -1.132 | 12.1 15.7 16.8 |
| 유지 | 1.1 | 2.2 | 3.9 | 0.3 | -0.6 | 0.006 0.010 -1.000 | 0.061 -0.275 -1.084 | 2.3 4.3 7.3 |


쿼터니언 크기 1.0000~1.0000. 앞으로 숙이면 중력 x > 0, 오른쪽으로 기울면 중력 y < 0 (절차서 4절). 이동·유지는 매단 상태라 몸통이 하네스에 따라 기울 수 있음.


자이로 ↔ 쿼터니언 변화 (같은 축이면 상관·기울기 > 0; 걸을 때는 표본 시각 차이로 0.7–0.9도 정상. 축 혼동·부호 오류 점검용)

| 축 | 쿼터니언 각속도 표준편차 rad/s | 상관 | 기울기 (자이로/쿼터니언) |
|---|---|---|---|
| x | 0.021 | 움직임 작음 | – |
| y | 0.028 | 움직임 작음 | – |
| z | 0.033 | 0.976 | 0.96 |


IMU ↔ 다리 기구학: 디딤발 발바닥이 바닥에 평평하다고 보고 관절 각(MJCF)으로 계산한 몸통 기울기와 IMU를 비교. 서기 자세는 hip+knee+ankle pitch 합이 0이라 발이 평평하면 몸통이 수직. 차이가 일정하면 IMU 장착(또는 가속도계) 기울기, 영점 오차 합, 발이 평평하지 않음(하네스가 몸통을 당김) 중 하나. 발이 바닥에 닿아 체중이 실렸을 때만 의미.

| 구간 | IMU 앞° | 기구학 앞° | 차이° | IMU 오른쪽° | 기구학 오른쪽° | 차이° |
|---|---|---|---|---|---|---|
| 유지 마지막 3 s (정책 켜기 직전) | -0.1 | -2.2 | 2.1 | -0.3 | -0.4 | 0.1 |

## 3. 서기 자세 (S2)

시작 자세 (첫 주기, deg): L hip roll -9.2, L hip yaw -8.1, L hip pitch +7.0, L knee pitch -10.5, L ankle pitch +0.9, L ankle roll +1.6, R hip roll +2.4, R hip yaw +3.2, R hip pitch +1.8, R knee pitch +10.4, R ankle pitch -8.2, R ankle roll +0.5

유지 구간 4.5~218.4 s (10693주기, 유지 시작 0.5 s 뒤부터). 목표−실제 = 서기 자세 − 엔코더 (드라이버 PD가 남긴 오차), τ = Kp·오차 − Kd·속도

| 관절 | 서기 목표° | 실제 평균° | 목표−실제 평균° | 표준편차° | PD 토크 평균 N·m | 좌우 합° (L+R) |
|---|---|---|---|---|---|---|
| L hip roll | 0.00 | 0.11 | -0.11 | 0.17 | -0.19 | -0.22 |
| L hip yaw | 0.00 | -0.21 | 0.21 | 0.19 | 0.37 | -0.09 |
| L hip pitch | 14.08 | 13.99 | 0.09 | 0.02 | 0.17 | 0.55 |
| L knee pitch | -22.92 | -23.67 | 0.76 | 0.43 | 1.34 | 0.97 |
| L ankle pitch | 8.84 | 6.71 | 2.13 | 0.15 | 2.67 | -1.77 |
| L ankle roll | 0.00 | -0.15 | 0.15 | 0.21 | 0.18 | -0.42 |
| R hip roll | 0.00 | -0.33 | 0.33 | 0.22 | 0.58 |  |
| R hip yaw | 0.00 | 0.12 | -0.12 | 0.14 | -0.21 |  |
| R hip pitch | -14.08 | -13.43 | -0.65 | 0.08 | -1.13 |  |
| R knee pitch | 22.92 | 24.65 | -1.73 | 0.65 | -3.03 |  |
| R ankle pitch | -8.84 | -8.48 | -0.36 | 0.07 | -0.45 |  |
| R ankle roll | 0.00 | -0.27 | 0.27 | 0.14 | 0.33 |  |


좌우 합: 오른쪽 관절은 왼쪽의 거울(부호 반대)이라 대칭이면 0. 최대 1.77°.

이동 끝 (서기 목표 도달 직후) 목표−실제°: L hip roll +0.5, L hip yaw +0.4, L hip pitch +0.3, L knee pitch -1.1, L ankle pitch +2.8, L ankle roll -0.5, R hip roll -0.2, R hip yaw -0.2, R hip pitch -0.7, R knee pitch +1.1, R ankle pitch -0.6, R ankle roll -0.5

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: 엔코더 응답 17304개가 npz 값과 정확히 일치 → t_npz = t_gui − 1022.733 s (차이 p5–p95 -4~+20 ms)


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| 0.05 | CLOSED_LOOP_CONTROL | 0 | 12개: R ankle pitch, R hip roll, L hip yaw, L hip pitch, R hip pitch, L knee pitch, R knee pitch, R ankle roll, L hip roll, R hip yaw, L ankle pitch, L ankle roll |
| 218.44 | IDLE | 0 | 12개: R ankle pitch, L hip pitch, L knee pitch, R knee pitch, L hip yaw, R hip pitch, R ankle roll, R hip roll, L ankle pitch, R hip yaw, L hip roll, L ankle roll |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 50 | 0.78 | 1.80 | 2.65 | 11.94 | 0.0 | 0.37 | 0.53 |
| L hip yaw | 3 | 10 | 1.02 | 1.37 | 2.17 | 11.94 | 0.0 | 0.56 | 0.56 |
| L hip pitch | 5 | 10 | 0.36 | 1.24 | 1.59 | 11.94 | 0.0 | 0.13 | 0.02 |
| L knee pitch | 7 | 10 | 1.93 | 2.22 | 2.99 | 11.94 | 0.0 | -0.93 | -0.88 |
| L ankle pitch | 11 | 10 | 2.59 | 2.98 | 3.24 | 9.57 | 0.0 | 0.99 | 0.80 |
| L ankle roll | 13 | 10 | 0.45 | 0.96 | 0.87 | 9.57 | 0.0 | 0.66 | 0.71 |
| R hip roll | 2 | 10 | 1.29 | 1.70 | 2.51 | 11.94 | 0.0 | 0.72 | 0.65 |
| R hip yaw | 4 | 10 | 0.63 | 1.06 | 2.02 | 11.94 | 0.0 | 0.27 | 0.36 |
| R hip pitch | 6 | 10 | 1.37 | 1.54 | 2.85 | 11.94 | 0.0 | 0.85 | 0.29 |
| R knee pitch | 8 | 10 | 3.66 | 3.88 | 4.68 | 11.94 | 0.0 | -0.99 | -0.94 |
| R ankle pitch | 12 | 10 | 0.50 | 0.75 | 1.00 | 9.57 | 0.0 | -0.84 | -0.36 |
| R ankle roll | 14 | 10 | 0.47 | 0.58 | 1.08 | 9.57 | 0.0 | 0.73 | 0.59 |


버스 전압 (Vbus, 2 s마다 node별): 최소 24.23 V, 중앙 24.58 V, 최대 24.92 V, 표본 5266개

## 7. 멈추기 직전

마지막 2 s (0.2 s 간격 + 마지막 주기). 멈춘 이유: `stop requested`. 안전 정지를 일으킨 주기는 기록되지 않음 (기록 전에 멈춤).

| t s | 단계 | 기울기° | 앞 숙임° | 오른쪽° | 최대 |오차|° | 최대 |τ| N·m | 포화 관절 수 | 작업 ms | 명령 |
|---|---|---|---|---|---|---|---|---|---|
| 216.39 | 유지 | 1.3 | 1.3 | -0.3 | L ankle pitch 2 | R knee pitch 2.6 | 0 | 7.2 | 0.00 0.00 0.00 |
| 216.59 | 유지 | 0.5 | 0.4 | -0.4 | L ankle pitch 2 | R knee pitch 3.2 | 0 | 6.3 | 0.00 0.00 0.00 |
| 216.79 | 유지 | 2.2 | -2.0 | -1.0 | L ankle pitch 2 | L ankle pitch 2.8 | 0 | 9.1 | 0.00 0.00 0.00 |
| 216.99 | 유지 | 2.1 | -2.0 | -0.8 | L ankle pitch 2 | L ankle pitch 2.8 | 0 | 8.2 | 0.00 0.00 0.00 |
| 217.19 | 유지 | 0.8 | -0.5 | -0.7 | L ankle pitch 2 | L ankle pitch 2.9 | 0 | 7.2 | 0.00 0.00 0.00 |
| 217.39 | 유지 | 0.4 | 0.3 | -0.2 | L ankle pitch 2 | L ankle pitch 3.0 | 0 | 7.0 | 0.00 0.00 0.00 |
| 217.59 | 유지 | 0.2 | 0.1 | 0.2 | L ankle pitch 2 | L ankle pitch 3.2 | 0 | 6.9 | 0.00 0.00 0.00 |
| 217.79 | 유지 | 0.8 | -0.2 | 0.7 | L ankle pitch 2 | L ankle pitch 2.3 | 0 | 9.3 | 0.00 0.00 0.00 |
| 217.99 | 유지 | 1.4 | -1.4 | 0.5 | L ankle pitch 2 | L ankle pitch 3.0 | 0 | 8.4 | 0.00 0.00 0.00 |
| 218.19 | 유지 | 2.0 | -2.0 | -0.1 | L ankle pitch 2 | L ankle pitch 2.8 | 0 | 7.4 | 0.00 0.00 0.00 |
| 218.37 | 유지 | 1.9 | -1.9 | -0.0 | L ankle pitch 2 | L ankle pitch 2.3 | 0 | 9.1 | 0.00 0.00 0.00 |

## 8. 이벤트·GUI 기록

events.txt
```
13:40:30.135 [npz -0.55 s] 시작 요청 (정책 real_clamp12, 앞으로 0.40 m/s, 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.5236, L hip yaw 부호 -1 영점 0.2441, L hip pitch 부호 -1 영점 3.8354, L knee pitch 부호 -1 영점 -3.3998, L ankle pitch 부호 -1 영점 0.9838, L ankle roll 부호 -1 영점 0.2539, R hip roll 부호 -1 영점 1.0262, R hip yaw 부호 -1 영점 1.3778, R hip pitch 부호 -1 영점 -3.1488, R knee pitch 부호 -1 
13:40:30.564 [npz -0.12 s] Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
13:40:34.739 [npz +4.05 s] 서기 자세 도달, 유지 중 (발이 바닥에 닿으면 '정책 켜기')
13:44:09.067 [npz +218.38 s] 멈춤 요청: 정책 보행 '멈춤' 버튼
13:44:09.889 [npz +219.20 s] 목표를 자른 주기 1 / 10919, 추종 오차 최대 2.8°, 버스 전압 최저 24.23 V (node 6)
13:44:09.890 [npz +219.20 s] 멈춤: 정책 보행 '멈춤' 버튼
13:44:11.005 [npz +220.32 s] Radxa 기록 → logs/policy_walk_20261130_134030_real_clamp12_12Nm/real_walk.npz (8364 KB) + real_walk_io.npz
```

gui_log.txt 중 경고·Radxa 줄
```
  1022.610 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261130_134030_real_clamp12_12Nm.npz', 'policy': 'real_clamp12', 'turn_policy': None, 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
  1241.116 [CAN] [Radxa] [bridge] 모두 힘 풀기 (정책 멈춤: 정책 보행 '멈춤' 버튼): IDLE 프레임 24개
  1241.116 [CAN] 모든 노드 IDLE 명령 (12개, 버스 2개)
  1241.560 [CAN] [Radxa] stopped: stop requested; log -> /home/radxa/motor_bridge/logs/real_walk_20261130_134030_real_clamp12_12Nm.npz
  1241.932 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'stopped', 'reason': "정책 보행 '멈춤' 버튼", 'log': '/home/radxa/motor_bridge/logs/real_walk_20261130_134030_real_clamp12_12Nm.npz', 'log_size': 8565502, 'io_log': '/home/radxa/motor_bridge/logs/real_walk_20261130_134030_real_clamp12_12Nm_io.npz', 'clamp_cycles': 1, 'sent': 10919, 'policy': 'real_clamp12', 'turn_policy': None, 'track_err_max_deg': 2.8}
```

## 그림

![overview.png](overview.png)
![joints.png](joints.png)
![torque.png](torque.png)
![last_seconds.png](last_seconds.png)
