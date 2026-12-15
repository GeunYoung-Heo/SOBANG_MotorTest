# 정책 보행 기록 분석: policy_walk_20261215_164448_real_clamp12_viblift+stopturn6_12Nm

## 한눈에

- ⚠ 엔코더 정체 응답 35번 (정책 중 0.00 %). 5주기 연속이면 Radxa가 멈춤.
- ℹ 정책을 켜지 않은 기록입니다 (이동·유지만).
- ℹ 운영자·GUI 쪽에서 멈춤: 멈춤: 수동조작 '멈춤' 버튼
- ✓ 주기 최대 21.2 ms (30 ms 넘은 적 없음).
- ✓ S2: 유지 중 모든 관절이 서기 목표 1° 안 (최대 0.71°).

## 개요

- 폴더: `logs\policy_walk_20261215_164448_real_clamp12_viblift+stopturn6_12Nm`
- 파일: real_walk.npz, real_walk_io.npz, status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-12-15T16:44:48.142, 시작 명령: [0.0, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12_viblift + 회전 정책 real_clamp12_stopturn6 (서기·회전, Radxa가 명령에 따라 바꿈) (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m (보낸 목표를 t_send·t_read 시각으로 맞춤 (582/582주기))
- 주기 582개, 11.6 s: 이동 4.0 s → 유지 7.6 s → 정책 0.0 s
- Radxa 멈춘 이유 (npz): `stop requested`
- GUI 이벤트: `멈춤: 수동조작 '멈춤' 버튼`
- meta.json ↔ npz: 관절 순서 같음, 부호 차이 0, 영점 차이 0.00e+00 turn

## 1. 타이밍·통신

Radxa 루프 (npz): 주기 = 이웃한 주기 시작 간격, 작업 = 한 주기에서 읽기+정책+전송에 든 시간

| 단계 | 주기 수 | 주기 p50 ms | p99 | 최대 | >25 ms | >30 ms | >30 연속 | 작업 p50 ms | p99 | 최대 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동 | 199 | 20.00 | 20.73 | 21.06 | 0 | 0 | 0 | 6.31 | 9.12 | 12.14 |
| 유지 | 382 | 20.00 | 20.88 | 21.19 | 0 | 0 | 0 | 6.31 | 10.59 | 15.43 |


엔코더 정체 응답 (움직이는 중인데 값이 직전 주기와 완전히 같음 = 8 ms 안에 새 응답 못 받음, 지난 값 사용)

정체 응답이 있는 주기 35개, 그중 6개 넘는 관절이 한꺼번에 정체 (읽기를 통째로 놓침, 보통 Radxa 쪽 지연) 0개

| 관절 | node | 이동 | 유지 | 정책 | 연속 최대 |
|---|---|---|---|---|---|
| L hip roll | 1 | 0 | 3 | 0 | 1 |
| L hip pitch | 5 | 0 | 3 | 0 | 1 |
| L knee pitch | 7 | 0 | 5 | 0 | 1 |
| L ankle pitch | 11 | 0 | 2 | 0 | 1 |
| L ankle roll | 13 | 3 | 4 | 0 | 1 |
| R hip roll | 2 | 0 | 6 | 0 | 1 |
| R hip yaw | 4 | 0 | 3 | 0 | 1 |
| R hip pitch | 6 | 0 | 1 | 0 | 1 |
| R knee pitch | 8 | 0 | 2 | 0 | 1 |
| R ankle pitch | 12 | 0 | 1 | 0 | 1 |
| R ankle roll | 14 | 0 | 2 | 0 | 1 |


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 42 | 4.14 | 4.93 | 4.98 | 3.05 | 6.58 | 7.20 | 0 |
| 유지 | 76 | 4.08 | 4.99 | 5.58 | 2.80 | 6.10 | 6.70 | 0 |

## 2. IMU

| 단계 | 기울기 평균° | p95 | 최대 | 앞 숙임 평균° | 오른쪽 기울기 평균° | 중력 평균 (x y z) | 자이로 평균 °/s (x y z) | |자이로| p99 °/s |
|---|---|---|---|---|---|---|---|---|
| 이동 | 2.0 | 2.2 | 2.2 | 1.5 | -1.2 | 0.026 0.022 -0.999 | 0.039 0.226 -0.085 | 1.5 2.0 2.2 |
| 유지 | 1.6 | 2.4 | 2.5 | 1.2 | -0.1 | 0.021 0.002 -1.000 | 0.350 -0.357 0.002 | 5.1 6.0 16.3 |


쿼터니언 크기 1.0000~1.0000. 앞으로 숙이면 중력 x > 0, 오른쪽으로 기울면 중력 y < 0 (절차서 4절). 이동·유지는 매단 상태라 몸통이 하네스에 따라 기울 수 있음.


자이로 ↔ 쿼터니언 변화 (같은 축이면 상관·기울기 > 0; 걸을 때는 표본 시각 차이로 0.7–0.9도 정상. 축 혼동·부호 오류 점검용)

| 축 | 쿼터니언 각속도 표준편차 rad/s | 상관 | 기울기 (자이로/쿼터니언) |
|---|---|---|---|
| x | 0.032 | 0.848 | 0.79 |
| y | 0.037 | 0.871 | 0.79 |
| z | 0.083 | 0.997 | 0.99 |


IMU ↔ 다리 기구학: 디딤발 발바닥이 바닥에 평평하다고 보고 관절 각(MJCF)으로 계산한 몸통 기울기와 IMU를 비교. 서기 자세는 hip+knee+ankle pitch 합이 0이라 발이 평평하면 몸통이 수직. 차이가 일정하면 IMU 장착(또는 가속도계) 기울기, 영점 오차 합, 발이 평평하지 않음(하네스가 몸통을 당김) 중 하나. 발이 바닥에 닿아 체중이 실렸을 때만 의미.

| 구간 | IMU 앞° | 기구학 앞° | 차이° | IMU 오른쪽° | 기구학 오른쪽° | 차이° |
|---|---|---|---|---|---|---|
| 유지 마지막 3 s (정책 켜기 직전) | 0.7 | -0.7 | 1.4 | 0.8 | -0.2 | 1.0 |

## 3. 서기 자세 (S2)

시작 자세 (첫 주기, deg): L hip roll +5.0, L hip yaw +2.5, L hip pitch -1.4, L knee pitch -0.4, L ankle pitch -4.9, L ankle roll +0.3, R hip roll +3.3, R hip yaw -1.9, R hip pitch -1.2, R knee pitch +6.8, R ankle pitch -5.2, R ankle roll +6.2

유지 구간 4.5~11.6 s (356주기, 유지 시작 0.5 s 뒤부터). 목표−실제 = 서기 자세 − 엔코더 (드라이버 PD가 남긴 오차), τ = Kp·오차 − Kd·속도

| 관절 | 서기 목표° | 실제 평균° | 목표−실제 평균° | 표준편차° | PD 토크 평균 N·m | 좌우 합° (L+R) |
|---|---|---|---|---|---|---|
| L hip roll | 0.00 | 0.05 | -0.05 | 0.09 | -0.08 | 0.38 |
| L hip yaw | 0.00 | 0.14 | -0.14 | 0.00 | -0.24 | -0.10 |
| L hip pitch | 14.08 | 13.47 | 0.61 | 0.01 | 1.07 | 0.10 |
| L knee pitch | -22.92 | -22.80 | -0.11 | 0.02 | -0.20 | -0.22 |
| L ankle pitch | 8.84 | 8.29 | 0.55 | 0.00 | 0.70 | -0.41 |
| L ankle roll | 0.00 | 0.23 | -0.23 | 0.00 | -0.30 | 0.34 |
| R hip roll | 0.00 | 0.32 | -0.32 | 0.03 | -0.55 |  |
| R hip yaw | 0.00 | -0.24 | 0.24 | 0.01 | 0.36 |  |
| R hip pitch | -14.08 | -13.37 | -0.71 | 0.03 | -1.22 |  |
| R knee pitch | 22.92 | 22.59 | 0.33 | 0.14 | 0.58 |  |
| R ankle pitch | -8.84 | -8.69 | -0.14 | 0.00 | -0.17 |  |
| R ankle roll | 0.00 | 0.10 | -0.10 | 0.08 | -0.13 |  |


좌우 합: 오른쪽 관절은 왼쪽의 거울(부호 반대)이라 대칭이면 0. 최대 0.41°.

이동 끝 (서기 목표 도달 직후) 목표−실제°: L hip roll -0.3, L hip yaw -0.4, L hip pitch +0.9, L knee pitch -0.7, L ankle pitch +0.7, L ankle roll -0.2, R hip roll -0.4, R hip yaw +0.4, R hip pitch -0.9, R knee pitch +0.6, R ankle pitch -0.7, R ankle roll -0.8

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: 엔코더 응답 3987개가 npz 값과 정확히 일치 → t_npz = t_gui − 43.868 s (차이 p5–p95 -5~+24 ms)


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| 0.04 | CLOSED_LOOP_CONTROL | 0 | 12개: R hip yaw, R ankle pitch, R hip roll, R hip pitch, R knee pitch, R ankle roll, L hip roll, L hip yaw, L hip pitch, L knee pitch, L ankle pitch, L ankle roll |
| 11.66 | IDLE | 0 | 12개: L hip roll, R hip roll, L hip yaw, R hip yaw, L hip pitch, R hip pitch, L knee pitch, R knee pitch, L ankle pitch, R ankle pitch, R ankle roll, L ankle roll |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 50 | 0.73 | 0.97 | 1.68 | 11.94 | 0.0 | 0.43 | 0.50 |
| L hip yaw | 3 | 10 | 0.59 | 0.74 | 1.35 | 11.94 | 0.0 | 0.36 | 0.19 |
| L hip pitch | 5 | 10 | 1.34 | 1.63 | 1.99 | 11.94 | 0.0 | 0.85 | 0.32 |
| L knee pitch | 7 | 10 | 0.57 | 0.65 | 1.18 | 11.94 | 0.0 | -0.23 | -0.09 |
| L ankle pitch | 11 | 10 | 0.63 | 0.76 | 1.03 | 9.57 | 0.0 | 0.94 | 0.40 |
| L ankle roll | 13 | 10 | 0.30 | 0.46 | 0.50 | 9.57 | 0.0 | 0.59 | 0.33 |
| R hip roll | 2 | 10 | 0.76 | 0.87 | 1.53 | 11.94 | 0.0 | 0.63 | 0.33 |
| R hip yaw | 4 | 10 | 0.76 | 0.94 | 1.35 | 11.94 | 0.0 | 0.48 | 0.33 |
| R hip pitch | 6 | 10 | 1.41 | 1.64 | 2.35 | 11.94 | 0.0 | 0.92 | 0.32 |
| R knee pitch | 8 | 10 | 0.93 | 1.14 | 1.73 | 11.94 | 0.0 | -0.71 | -0.56 |
| R ankle pitch | 12 | 10 | 0.62 | 0.98 | 0.88 | 9.57 | 0.0 | -0.78 | -0.65 |
| R ankle roll | 14 | 10 | 0.68 | 0.78 | 0.89 | 9.57 | 0.0 | 0.73 | 0.71 |


버스 전압 (Vbus, 2 s마다 node별): 최소 24.55 V, 중앙 24.84 V, 최대 25.04 V, 표본 321개

## 7. 멈추기 직전

마지막 2 s (0.2 s 간격 + 마지막 주기). 멈춘 이유: `stop requested`. 안전 정지를 일으킨 주기는 기록되지 않음 (기록 전에 멈춤).

| t s | 단계 | 기울기° | 앞 숙임° | 오른쪽° | 최대 |오차|° | 최대 |τ| N·m | 포화 관절 수 | 작업 ms | 명령 |
|---|---|---|---|---|---|---|---|---|---|
| 9.62 | 유지 | 0.9 | 0.8 | 0.3 | R hip pitch 1 | L hip pitch 2.0 | 0 | 8.1 | 0.00 0.00 0.00 |
| 9.82 | 유지 | 0.5 | 0.3 | 0.4 | R hip pitch 1 | R hip pitch 1.4 | 0 | 8.3 | 0.00 0.00 0.00 |
| 10.02 | 유지 | 0.1 | 0.0 | 0.1 | R hip pitch 1 | R hip pitch 1.7 | 0 | 6.2 | 0.00 0.00 0.00 |
| 10.22 | 유지 | 0.9 | 0.8 | -0.2 | R hip pitch 1 | L hip pitch 1.3 | 0 | 9.0 | 0.00 0.00 0.00 |
| 10.42 | 유지 | 0.7 | 0.5 | 0.5 | R hip pitch 1 | L hip pitch 1.5 | 0 | 6.4 | 0.00 0.00 0.00 |
| 10.62 | 유지 | 0.8 | 0.1 | 0.8 | R hip pitch 1 | R hip pitch 1.7 | 0 | 6.7 | 0.00 0.00 0.00 |
| 10.82 | 유지 | 0.3 | 0.3 | 0.2 | R hip pitch 1 | R hip pitch 2.1 | 0 | 6.1 | 0.00 0.00 0.00 |
| 11.02 | 유지 | 1.2 | 1.0 | 0.6 | R hip pitch 1 | R hip pitch 1.4 | 0 | 8.4 | 0.00 0.00 0.00 |
| 11.22 | 유지 | 1.3 | 0.8 | 1.0 | R hip pitch 1 | L hip pitch 0.8 | 0 | 7.0 | 0.00 0.00 0.00 |
| 11.42 | 유지 | 1.1 | -0.5 | 1.0 | R hip pitch 1 | R hip pitch 1.6 | 0 | 6.8 | 0.00 0.00 0.00 |
| 11.62 | 유지 | 1.2 | -0.2 | 1.2 | R hip pitch 1 | R knee pitch 1.5 | 0 | 5.9 | 0.00 0.00 0.00 |
| 11.62 | 유지 | 1.2 | -0.2 | 1.2 | R hip pitch 1 | R knee pitch 1.5 | 0 | 5.9 | 0.00 0.00 0.00 |

## 8. 이벤트·GUI 기록

events.txt
```
16:44:48.149 [npz -1.21 s] 시작 요청 (수동조작: real_clamp12_viblift 걷기 + real_clamp12_stopturn6 멈춤·서기·회전, 정책을 켜면 서기, 영점 가동범위 기반 팀 영점 (12-08), 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.6265, L hip yaw 부호 -1 영점 0.3061, L hip pitch 부호 -1 영점 1.6793, L knee pitch 부호 -1 영점 -2.5318, L ankle pitch 부호 -1 영점 1.1250, L ankle roll 부호 -1 영점 0.2123, R hip roll 부호 -1 영점 1.0897, R hip 
16:44:48.916 [npz -0.44 s] Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12_viblift, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
16:44:53.397 [npz +4.04 s] 서기 자세 도달, 유지 중 (발이 바닥에 닿으면 '정책 켜기')
16:45:00.968 [npz +11.61 s] 멈춤 요청: 수동조작 '멈춤' 버튼
16:45:01.115 [npz +11.74 s] 목표를 자른 주기 0 / 583, 추종 오차 최대 1.1°, 버스 전압 최저 24.55 V (node 6)
16:45:01.125 [npz +11.77 s] 멈춤: 수동조작 '멈춤' 버튼
16:45:02.561 [npz +13.20 s] Radxa 기록 → logs/policy_walk_20261215_164448_real_clamp12_viblift+stopturn6_12Nm/real_walk.npz (451 KB) + real_walk_io.npz
```

gui_log.txt 중 경고·Radxa 줄
```
    43.426 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261215_164448_real_clamp12_viblift-stopturn6_12Nm.npz', 'policy': 'real_clamp12_viblift', 'turn_policy': 'real_clamp12_stopturn6', 'stand_policy': 'turn', 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
    55.483 [CAN] 모든 노드 IDLE 명령 (12개, 버스 2개)
    55.520 [CAN] [Radxa] [bridge] 모두 힘 풀기 (정책 멈춤: 수동조작 '멈춤' 버튼): IDLE 프레임 35개
    55.568 [CAN] [Radxa] stopped: stop requested; log -> /home/radxa/motor_bridge/logs/real_walk_20261215_164448_real_clamp12_viblift-stopturn6_12Nm.npz
    55.623 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'stopped', 'reason': "수동조작 '멈춤' 버튼", 'log': '/home/radxa/motor_bridge/logs/real_walk_20261215_164448_real_clamp12_viblift-stopturn6_12Nm.npz', 'log_size': 462078, 'io_log': '/home/radxa/motor_bridge/logs/real_walk_20261215_164448_real_clamp12_viblift-stopturn6_12Nm_io.npz', 'clamp_cycles': 0, 'sent': 583, 'policy': 'real_clamp12_viblift', 'turn_policy': 'real_clamp12_stopturn6', 'track_err_max_deg': 1.1}
```

## 그림

![overview.png](overview.png)
![joints.png](joints.png)
![torque.png](torque.png)
![last_seconds.png](last_seconds.png)
