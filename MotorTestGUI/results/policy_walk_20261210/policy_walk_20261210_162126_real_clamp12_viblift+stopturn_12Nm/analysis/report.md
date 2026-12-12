# 정책 보행 기록 분석: policy_walk_20261210_162126_real_clamp12_viblift+stopturn_12Nm

## 한눈에

- ⚠ 정책 켜기 직전(발이 바닥에 닿은 서기 자세) IMU가 다리 기구학보다 앞 +18.1°, 오른쪽 +2.3° 기울어 있음 (학습 IMU 장착 기울기 ±2°). 수평계로 몸통 실제 기울기 확인 필요.
- ⚠ S2: 서기 자세 목표와 1° 넘게 차이: L hip pitch +4.0°, R hip pitch -3.3°, R ankle pitch -1.3° (마찰 0.36 N·m ≈ 0.2°, 다리 무게 포함).
- ℹ 정책을 켜지 않은 기록입니다 (이동·유지만).
- ℹ 운영자·GUI 쪽에서 멈춤: 멈춤: 모두 힘 풀기 (Esc / 빨간 버튼)
- ℹ 엔코더 정체 응답 6번 (정책 중 0.00 %). 5주기 연속이면 Radxa가 멈춤.
- ℹ 엔코더 읽기가 8 ms 기다림 한도에 닿은 표본이 있습니다 (최대 8.6 ms).
- ℹ 유지(매단 상태) 중 몸통 기울기 앞 +12.5°, 오른쪽 +2.1°. 하네스 때문일 수도 있음. 바닥에 똑바로 세웠을 때도 2°를 넘으면 장착 기울기(학습 ±2°) 확인.
- ✓ 주기 최대 21.0 ms (30 ms 넘은 적 없음).

## 개요

- 폴더: `logs\policy_walk_20261210_162126_real_clamp12_viblift+stopturn_12Nm`
- 파일: real_walk.npz, real_walk_io.npz, status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-12-10T16:21:26.199, 시작 명령: [0.0, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12_viblift + 회전 정책 real_clamp12_stopturn (서기·회전, Radxa가 명령에 따라 바꿈) (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m (보낸 목표를 t_send·t_read 시각으로 맞춤 (245/245주기))
- 주기 245개, 4.9 s: 이동 4.0 s → 유지 0.9 s → 정책 0.0 s
- Radxa 멈춘 이유 (npz): `stop requested`
- GUI 이벤트: `멈춤: 모두 힘 풀기 (Esc / 빨간 버튼)`
- meta.json ↔ npz: 관절 순서 같음, 부호 차이 0, 영점 차이 0.00e+00 turn

## 1. 타이밍·통신

Radxa 루프 (npz): 주기 = 이웃한 주기 시작 간격, 작업 = 한 주기에서 읽기+정책+전송에 든 시간

| 단계 | 주기 수 | 주기 p50 ms | p99 | 최대 | >25 ms | >30 ms | >30 연속 | 작업 p50 ms | p99 | 최대 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동 | 199 | 20.00 | 20.65 | 20.91 | 0 | 0 | 0 | 8.65 | 11.96 | 13.87 |
| 유지 | 45 | 20.00 | 20.60 | 21.01 | 0 | 0 | 0 | 8.61 | 11.65 | 11.90 |


엔코더 정체 응답 (움직이는 중인데 값이 직전 주기와 완전히 같음 = 8 ms 안에 새 응답 못 받음, 지난 값 사용)

정체 응답이 있는 주기 6개, 그중 6개 넘는 관절이 한꺼번에 정체 (읽기를 통째로 놓침, 보통 Radxa 쪽 지연) 0개

| 관절 | node | 이동 | 유지 | 정책 | 연속 최대 |
|---|---|---|---|---|---|
| L hip roll | 1 | 1 | 1 | 0 | 1 |
| L ankle roll | 13 | 1 | 0 | 0 | 1 |
| R hip yaw | 4 | 0 | 1 | 0 | 1 |
| R ankle roll | 14 | 2 | 0 | 0 | 1 |


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 42 | 5.79 | 8.64 | 8.64 | 2.90 | 69.99 | 114.80 | 0 |
| 유지 | 9 | 5.90 | 6.17 | 6.18 | 3.10 | 6.80 | 6.90 | 0 |

## 2. IMU

| 단계 | 기울기 평균° | p95 | 최대 | 앞 숙임 평균° | 오른쪽 기울기 평균° | 중력 평균 (x y z) | 자이로 평균 °/s (x y z) | |자이로| p99 °/s |
|---|---|---|---|---|---|---|---|---|
| 이동 | 5.9 | 12.2 | 12.3 | 5.7 | 1.0 | 0.099 -0.017 -0.992 | 0.431 3.034 -1.728 | 5.7 9.8 7.1 |
| 유지 | 12.7 | 13.8 | 13.8 | 12.5 | 2.1 | 0.217 -0.035 -0.976 | 1.285 1.249 -1.347 | 7.2 6.4 4.7 |


쿼터니언 크기 1.0000~1.0000. 앞으로 숙이면 중력 x > 0, 오른쪽으로 기울면 중력 y < 0 (절차서 4절). 이동·유지는 매단 상태라 몸통이 하네스에 따라 기울 수 있음.


자이로 ↔ 쿼터니언 변화 (같은 축이면 상관·기울기 > 0; 걸을 때는 표본 시각 차이로 0.7–0.9도 정상. 축 혼동·부호 오류 점검용)

| 축 | 쿼터니언 각속도 표준편차 rad/s | 상관 | 기울기 (자이로/쿼터니언) |
|---|---|---|---|
| x | 0.046 | 0.894 | 0.82 |
| y | 0.059 | 0.856 | 0.85 |
| z | 0.043 | 0.980 | 0.98 |


IMU ↔ 다리 기구학: 디딤발 발바닥이 바닥에 평평하다고 보고 관절 각(MJCF)으로 계산한 몸통 기울기와 IMU를 비교. 서기 자세는 hip+knee+ankle pitch 합이 0이라 발이 평평하면 몸통이 수직. 차이가 일정하면 IMU 장착(또는 가속도계) 기울기, 영점 오차 합, 발이 평평하지 않음(하네스가 몸통을 당김) 중 하나. 발이 바닥에 닿아 체중이 실렸을 때만 의미.

| 구간 | IMU 앞° | 기구학 앞° | 차이° | IMU 오른쪽° | 기구학 오른쪽° | 차이° |
|---|---|---|---|---|---|---|
| 유지 마지막 3 s (정책 켜기 직전) | 12.5 | -5.5 | 18.1 | 2.1 | -0.2 | 2.3 |

## 3. 서기 자세 (S2)

시작 자세 (첫 주기, deg): L hip roll +0.8, L hip yaw -2.2, L hip pitch -78.1, L knee pitch -1.5, L ankle pitch -29.7, L ankle roll +0.3, R hip roll +1.6, R hip yaw +3.8, R hip pitch +82.4, R knee pitch +0.0, R ankle pitch +27.3, R ankle roll -1.5

유지 구간 4.5~4.9 s (19주기, 유지 시작 0.5 s 뒤부터). 목표−실제 = 서기 자세 − 엔코더 (드라이버 PD가 남긴 오차), τ = Kp·오차 − Kd·속도

| 관절 | 서기 목표° | 실제 평균° | 목표−실제 평균° | 표준편차° | PD 토크 평균 N·m | 좌우 합° (L+R) |
|---|---|---|---|---|---|---|
| L hip roll | 0.00 | -0.08 | 0.08 | 0.00 | 0.24 | 0.18 |
| L hip yaw | 0.00 | -0.20 | 0.20 | 0.00 | 0.15 | -0.12 |
| L hip pitch | 14.08 | 10.05 | 4.03 | 0.00 | 7.13 | -0.75 |
| L knee pitch | -22.92 | -23.57 | 0.65 | 0.01 | 1.25 | 0.20 |
| L ankle pitch | 8.84 | 8.13 | 0.70 | 0.00 | 0.95 | 0.57 |
| L ankle roll | 0.00 | 0.24 | -0.24 | 0.00 | -0.33 | 0.09 |
| R hip roll | 0.00 | 0.26 | -0.26 | 0.01 | -0.48 |  |
| R hip yaw | 0.00 | 0.08 | -0.08 | 0.00 | -0.20 |  |
| R hip pitch | -14.08 | -10.80 | -3.28 | 0.01 | -5.72 |  |
| R knee pitch | 22.92 | 23.76 | -0.85 | 0.01 | -1.46 |  |
| R ankle pitch | -8.84 | -7.56 | -1.27 | 0.00 | -1.55 |  |
| R ankle roll | 0.00 | -0.15 | 0.15 | 0.00 | 0.20 |  |


좌우 합: 오른쪽 관절은 왼쪽의 거울(부호 반대)이라 대칭이면 0. 최대 0.75°.

이동 끝 (서기 목표 도달 직후) 목표−실제°: L hip roll +0.0, L hip yaw +0.4, L hip pitch +7.2, L knee pitch +0.3, L ankle pitch +1.1, L ankle roll -0.2, R hip roll -0.3, R hip yaw -0.4, R hip pitch -5.2, R knee pitch -0.3, R ankle pitch -1.4, R ankle roll +0.1

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: 엔코더 응답 2732개가 npz 값과 정확히 일치 → t_npz = t_gui − 1239.353 s (차이 p5–p95 -5~+21 ms)


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| 0.08 | CLOSED_LOOP_CONTROL | 0 | 12개: L hip pitch, L hip roll, L hip yaw, L knee pitch, L ankle pitch, R ankle pitch, L ankle roll, R hip roll, R hip yaw, R hip pitch, R knee pitch, R ankle roll |
| 4.96 | IDLE | 0 | 12개: R ankle pitch, L hip roll, L hip yaw, L hip pitch, L knee pitch, L ankle pitch, L ankle roll, R hip roll, R hip yaw, R hip pitch, R knee pitch, R ankle roll |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 50 | 0.42 | 0.59 | 1.44 | 11.94 | 0.0 | 0.18 | 0.36 |
| L hip yaw | 3 | 10 | 0.61 | 0.68 | 1.73 | 11.94 | 0.0 | 0.44 | 0.35 |
| L hip pitch | 5 | 10 | 8.09 | 9.46 | 10.25 | 11.94 | 0.0 | 1.04 | 0.98 |
| L knee pitch | 7 | 10 | 1.30 | 1.64 | 1.77 | 11.94 | 0.0 | -0.79 | -0.66 |
| L ankle pitch | 11 | 10 | 0.86 | 1.00 | 1.13 | 9.57 | 0.0 | 0.95 | 0.55 |
| L ankle roll | 13 | 10 | 0.29 | 0.32 | 0.52 | 9.57 | 0.0 | 0.59 | 0.36 |
| R hip roll | 2 | 10 | 0.62 | 0.68 | 1.19 | 11.94 | 0.0 | 0.45 | 0.20 |
| R hip yaw | 4 | 10 | 0.68 | 0.90 | 1.77 | 11.94 | 0.0 | 0.44 | 0.30 |
| R hip pitch | 6 | 10 | 5.93 | 6.36 | 7.20 | 11.94 | 0.0 | 1.04 | 0.97 |
| R knee pitch | 8 | 10 | 1.47 | 1.60 | 2.17 | 11.94 | 0.0 | -0.75 | -0.77 |
| R ankle pitch | 12 | 10 | 1.26 | 1.34 | 1.52 | 9.57 | 0.0 | -0.88 | -0.73 |
| R ankle roll | 14 | 10 | 0.57 | 0.65 | 0.84 | 9.57 | 0.0 | 0.79 | 0.63 |


버스 전압 (Vbus, 2 s마다 node별): 최소 22.30 V, 중앙 22.52 V, 최대 22.72 V, 표본 143개

## 7. 멈추기 직전

마지막 2 s (0.2 s 간격 + 마지막 주기). 멈춘 이유: `stop requested`. 안전 정지를 일으킨 주기는 기록되지 않음 (기록 전에 멈춤).

| t s | 단계 | 기울기° | 앞 숙임° | 오른쪽° | 최대 |오차|° | 최대 |τ| N·m | 포화 관절 수 | 작업 ms | 명령 |
|---|---|---|---|---|---|---|---|---|---|
| 2.88 | 이동 | 8.2 | 8.2 | 0.9 | L hip pitch 5 | L hip pitch 6.0 | 0 | 8.9 | 0.00 0.00 0.00 |
| 3.08 | 이동 | 9.6 | 9.6 | 1.1 | L hip pitch 5 | L hip pitch 6.3 | 0 | 8.6 | 0.00 0.00 0.00 |
| 3.28 | 이동 | 11.0 | 11.0 | 1.2 | L hip pitch 5 | L hip pitch 6.6 | 0 | 7.9 | 0.00 0.00 0.00 |
| 3.48 | 이동 | 12.2 | 12.1 | 1.3 | L hip pitch 6 | L hip pitch 6.3 | 0 | 9.7 | 0.00 0.00 0.00 |
| 3.68 | 이동 | 12.2 | 12.1 | 1.6 | L hip pitch 6 | L hip pitch 7.5 | 0 | 7.8 | 0.00 0.00 0.00 |
| 3.88 | 이동 | 12.3 | 12.2 | 1.5 | L hip pitch 7 | L hip pitch 10.0 | 0 | 9.5 | 0.00 0.00 0.00 |
| 4.08 | 유지 | 12.4 | 12.3 | 1.7 | L hip pitch 5 | L hip pitch 6.4 | 0 | 8.6 | 0.00 0.00 0.00 |
| 4.28 | 유지 | 12.2 | 12.0 | 1.9 | L hip pitch 4 | L hip pitch 7.3 | 0 | 9.0 | 0.00 0.00 0.00 |
| 4.48 | 유지 | 12.7 | 12.6 | 2.2 | L hip pitch 4 | L hip pitch 6.9 | 0 | 10.9 | 0.00 0.00 0.00 |
| 4.68 | 유지 | 12.9 | 12.7 | 2.0 | L hip pitch 4 | L hip pitch 6.8 | 0 | 11.3 | 0.00 0.00 0.00 |
| 4.88 | 유지 | 13.8 | 13.5 | 2.7 | L hip pitch 4 | L hip pitch 7.5 | 0 | 7.3 | 0.00 0.00 0.00 |
| 4.88 | 유지 | 13.8 | 13.5 | 2.7 | L hip pitch 4 | L hip pitch 7.5 | 0 | 7.3 | 0.00 0.00 0.00 |

## 8. 이벤트·GUI 기록

events.txt
```
16:21:26.206 [npz -0.51 s] 시작 요청 (수동조작: real_clamp12_viblift 걷기 + real_clamp12_stopturn 멈춤·서기·회전, 정책을 켜면 서기, 영점 가동범위 기반 팀 영점 (12-08), 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.6265, L hip yaw 부호 -1 영점 0.3061, L hip pitch 부호 -1 영점 0.6793, L knee pitch 부호 -1 영점 0.4682, L ankle pitch 부호 -1 영점 1.1250, L ankle roll 부호 -1 영점 0.2123, R hip roll 부호 -1 영점 0.0897, R hip ya
16:21:26.364 [npz -0.35 s] Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12_viblift, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
16:21:30.785 [npz +4.07 s] 서기 자세 도달, 유지 중 (발이 바닥에 닿으면 '정책 켜기')
16:21:31.586 [npz +4.87 s] 멈춤 요청: 모두 힘 풀기 (Esc / 빨간 버튼)
16:21:31.650 [npz +4.94 s] 목표를 자른 주기 0 / 246, 추종 오차 최대 7.6°, 버스 전압 최저 22.30 V (node 6)
16:21:31.656 [npz +4.94 s] 멈춤: 모두 힘 풀기 (Esc / 빨간 버튼)
16:21:32.843 [npz +6.13 s] Radxa 기록 → logs/policy_walk_20261210_162126_real_clamp12_viblift+stopturn_12Nm/real_walk.npz (193 KB) + real_walk_io.npz
```

gui_log.txt 중 경고·Radxa 줄
```
  1239.003 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261210_162126_real_clamp12_viblift-stopturn_12Nm.npz', 'policy': 'real_clamp12_viblift', 'turn_policy': 'real_clamp12_stopturn', 'stand_policy': 'turn', 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
  1244.228 [CAN] 모든 노드 IDLE 명령 (12개, 버스 2개)
  1244.242 [CAN] [Radxa] [bridge] 모두 힘 풀기 (정책 멈춤: 모두 힘 풀기 (Esc / 빨간 버튼)): IDLE 프레임 48개
  1244.269 [CAN] [Radxa] stopped: stop requested; log -> /home/radxa/motor_bridge/logs/real_walk_20261210_162126_real_clamp12_viblift-stopturn_12Nm.npz
  1244.289 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'stopped', 'reason': '모두 힘 풀기 (Esc / 빨간 버튼)', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261210_162126_real_clamp12_viblift-stopturn_12Nm.npz', 'log_size': 197870, 'io_log': '/home/radxa/motor_bridge/logs/real_walk_20261210_162126_real_clamp12_viblift-stopturn_12Nm_io.npz', 'clamp_cycles': 0, 'sent': 246, 'policy': 'real_clamp12_viblift', 'turn_policy': 'real_clamp12_stopturn', 'track_err_max_deg': 7.6}
  1244.535 [CAN] 모든 노드 IDLE 명령 (12개, 버스 2개)
```

## 그림

![overview.png](overview.png)
![joints.png](joints.png)
![torque.png](torque.png)
![last_seconds.png](last_seconds.png)
