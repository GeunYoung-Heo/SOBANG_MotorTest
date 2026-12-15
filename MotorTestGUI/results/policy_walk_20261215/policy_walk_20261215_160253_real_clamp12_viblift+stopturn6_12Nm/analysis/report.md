# 정책 보행 기록 분석: policy_walk_20261215_160253_real_clamp12_viblift+stopturn6_12Nm

## 한눈에

- ⚠ 정책 켜기 직전(발이 바닥에 닿은 서기 자세) IMU가 다리 기구학보다 앞 +2.5°, 오른쪽 -0.1° 기울어 있음 (학습 IMU 장착 기울기 ±2°). 수평계로 몸통 실제 기울기 확인 필요.
- ⚠ S2: 서기 자세 목표와 1° 넘게 차이: L knee pitch +1.4°, R knee pitch -1.1° (마찰 0.36 N·m ≈ 0.2°, 다리 무게 포함).
- ℹ 정책을 켜지 않은 기록입니다 (이동·유지만).
- ℹ 운영자·GUI 쪽에서 멈춤: 멈춤: GUI에서 0.5 s 동안 아무것도 안 옴
- ℹ 엔코더 정체 응답 180번 (정책 중 0.00 %). 5주기 연속이면 Radxa가 멈춤.
- ℹ 엔코더 읽기가 8 ms 기다림 한도에 닿은 표본이 있습니다 (최대 8.4 ms).
- ✓ 주기 최대 21.4 ms (30 ms 넘은 적 없음).

## 개요

- 폴더: `logs\policy_walk_20261215_160253_real_clamp12_viblift+stopturn6_12Nm`
- 파일: real_walk.npz, real_walk_io.npz, status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-12-15T16:02:53.812, 시작 명령: [0.0, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12_viblift + 회전 정책 real_clamp12_stopturn6 (서기·회전, Radxa가 명령에 따라 바꿈) (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m (보낸 목표를 t_send·t_read 시각으로 맞춤 (2317/2317주기))
- 주기 2317개, 46.3 s: 이동 4.0 s → 유지 42.3 s → 정책 0.0 s
- Radxa 멈춘 이유 (npz): `stop requested`
- GUI 이벤트: `멈춤: GUI에서 0.5 s 동안 아무것도 안 옴`
- meta.json ↔ npz: 관절 순서 같음, 부호 차이 0, 영점 차이 0.00e+00 turn

## 1. 타이밍·통신

Radxa 루프 (npz): 주기 = 이웃한 주기 시작 간격, 작업 = 한 주기에서 읽기+정책+전송에 든 시간

| 단계 | 주기 수 | 주기 p50 ms | p99 | 최대 | >25 ms | >30 ms | >30 연속 | 작업 p50 ms | p99 | 최대 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동 | 199 | 20.00 | 20.83 | 20.89 | 0 | 0 | 0 | 8.13 | 11.75 | 14.06 |
| 유지 | 2117 | 20.00 | 20.67 | 21.40 | 0 | 0 | 0 | 8.06 | 11.99 | 17.31 |


엔코더 정체 응답 (움직이는 중인데 값이 직전 주기와 완전히 같음 = 8 ms 안에 새 응답 못 받음, 지난 값 사용)

정체 응답이 있는 주기 166개, 그중 6개 넘는 관절이 한꺼번에 정체 (읽기를 통째로 놓침, 보통 Radxa 쪽 지연) 0개

| 관절 | node | 이동 | 유지 | 정책 | 연속 최대 |
|---|---|---|---|---|---|
| L hip roll | 1 | 0 | 11 | 0 | 1 |
| L hip yaw | 3 | 0 | 14 | 0 | 1 |
| L hip pitch | 5 | 0 | 16 | 0 | 1 |
| L knee pitch | 7 | 0 | 22 | 0 | 2 |
| L ankle pitch | 11 | 0 | 19 | 0 | 1 |
| L ankle roll | 13 | 0 | 14 | 0 | 1 |
| R hip roll | 2 | 0 | 10 | 0 | 2 |
| R hip yaw | 4 | 1 | 11 | 0 | 1 |
| R hip pitch | 6 | 0 | 17 | 0 | 1 |
| R knee pitch | 8 | 0 | 14 | 0 | 1 |
| R ankle pitch | 12 | 0 | 17 | 0 | 1 |
| R ankle roll | 14 | 0 | 14 | 0 | 1 |


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 41 | 5.94 | 8.20 | 8.34 | 3.20 | 9.56 | 12.00 | 0 |
| 유지 | 418 | 5.81 | 7.80 | 8.45 | 3.20 | 7.18 | 9.00 | 0 |

## 2. IMU

| 단계 | 기울기 평균° | p95 | 최대 | 앞 숙임 평균° | 오른쪽 기울기 평균° | 중력 평균 (x y z) | 자이로 평균 °/s (x y z) | |자이로| p99 °/s |
|---|---|---|---|---|---|---|---|---|
| 이동 | 1.4 | 1.7 | 1.7 | 1.3 | -0.2 | 0.023 0.003 -1.000 | 0.573 -0.476 0.630 | 2.2 2.6 11.2 |
| 유지 | 0.2 | 1.1 | 2.1 | 0.0 | -0.0 | 0.000 0.000 -1.000 | 0.315 -0.531 -0.558 | 1.2 3.4 3.8 |


쿼터니언 크기 1.0000~1.0000. 앞으로 숙이면 중력 x > 0, 오른쪽으로 기울면 중력 y < 0 (절차서 4절). 이동·유지는 매단 상태라 몸통이 하네스에 따라 기울 수 있음.


자이로 ↔ 쿼터니언 변화 (같은 축이면 상관·기울기 > 0; 걸을 때는 표본 시각 차이로 0.7–0.9도 정상. 축 혼동·부호 오류 점검용)

| 축 | 쿼터니언 각속도 표준편차 rad/s | 상관 | 기울기 (자이로/쿼터니언) |
|---|---|---|---|
| x | 0.009 | 움직임 작음 | – |
| y | 0.013 | 움직임 작음 | – |
| z | 0.020 | 움직임 작음 | – |


IMU ↔ 다리 기구학: 디딤발 발바닥이 바닥에 평평하다고 보고 관절 각(MJCF)으로 계산한 몸통 기울기와 IMU를 비교. 서기 자세는 hip+knee+ankle pitch 합이 0이라 발이 평평하면 몸통이 수직. 차이가 일정하면 IMU 장착(또는 가속도계) 기울기, 영점 오차 합, 발이 평평하지 않음(하네스가 몸통을 당김) 중 하나. 발이 바닥에 닿아 체중이 실렸을 때만 의미.

| 구간 | IMU 앞° | 기구학 앞° | 차이° | IMU 오른쪽° | 기구학 오른쪽° | 차이° |
|---|---|---|---|---|---|---|
| 유지 마지막 3 s (정책 켜기 직전) | -0.1 | -2.5 | 2.5 | -0.1 | 0.1 | -0.1 |

## 3. 서기 자세 (S2)

시작 자세 (첫 주기, deg): L hip roll +7.5, L hip yaw +1.2, L hip pitch -1.1, L knee pitch -2.2, L ankle pitch -1.4, L ankle roll +7.1, R hip roll +7.2, R hip yaw +2.1, R hip pitch -1.1, R knee pitch +1.1, R ankle pitch +1.0, R ankle roll +2.0

유지 구간 4.5~46.3 s (2092주기, 유지 시작 0.5 s 뒤부터). 목표−실제 = 서기 자세 − 엔코더 (드라이버 PD가 남긴 오차), τ = Kp·오차 − Kd·속도

| 관절 | 서기 목표° | 실제 평균° | 목표−실제 평균° | 표준편차° | PD 토크 평균 N·m | 좌우 합° (L+R) |
|---|---|---|---|---|---|---|
| L hip roll | 0.00 | -0.14 | 0.14 | 0.05 | 0.24 | 0.13 |
| L hip yaw | 0.00 | 0.19 | -0.19 | 0.01 | -0.34 | 0.31 |
| L hip pitch | 14.08 | 13.85 | 0.24 | 0.06 | 0.41 | 0.26 |
| L knee pitch | -22.92 | -24.28 | 1.36 | 0.25 | 2.40 | -0.28 |
| L ankle pitch | 8.84 | 7.98 | 0.86 | 0.10 | 1.08 | -0.55 |
| L ankle roll | 0.00 | -0.17 | 0.17 | 0.07 | 0.21 | 0.08 |
| R hip roll | 0.00 | 0.27 | -0.27 | 0.01 | -0.48 |  |
| R hip yaw | 0.00 | 0.12 | -0.12 | 0.00 | -0.21 |  |
| R hip pitch | -14.08 | -13.58 | -0.50 | 0.03 | -0.89 |  |
| R knee pitch | 22.92 | 24.00 | -1.08 | 0.22 | -1.91 |  |
| R ankle pitch | -8.84 | -8.53 | -0.31 | 0.04 | -0.38 |  |
| R ankle roll | 0.00 | 0.25 | -0.25 | 0.03 | -0.31 |  |


좌우 합: 오른쪽 관절은 왼쪽의 거울(부호 반대)이라 대칭이면 0. 최대 0.55°.

이동 끝 (서기 목표 도달 직후) 목표−실제°: L hip roll -0.4, L hip yaw -0.4, L hip pitch +0.8, L knee pitch -0.8, L ankle pitch +0.5, L ankle roll -0.2, R hip roll -0.5, R hip yaw -0.4, R hip pitch -0.9, R knee pitch +0.7, R ankle pitch -0.7, R ankle roll -0.8

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: 엔코더 응답 3810개가 npz 값과 정확히 일치 → t_npz = t_gui − 48.821 s (차이 p5–p95 -5~+26 ms)


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| 0.07 | CLOSED_LOOP_CONTROL | 0 | 12개: R ankle pitch, L hip yaw, R hip pitch, L knee pitch, R knee pitch, L ankle pitch, R ankle roll, L hip roll, R hip roll, L hip pitch, L ankle roll, R hip yaw |
| 46.80 | IDLE | 0 | 12개: L hip roll, L hip yaw, L hip pitch, L knee pitch, L ankle pitch, L ankle roll, R hip roll, R hip yaw, R hip pitch, R knee pitch, R ankle pitch, R ankle roll |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 50 | 0.49 | 1.04 | 2.81 | 11.94 | 0.0 | 0.26 | 0.38 |
| L hip yaw | 3 | 10 | 0.52 | 0.69 | 1.71 | 11.94 | 0.0 | 0.34 | 0.12 |
| L hip pitch | 5 | 10 | 1.05 | 1.46 | 1.94 | 11.94 | 0.0 | 0.57 | 0.29 |
| L knee pitch | 7 | 10 | 2.61 | 2.84 | 3.62 | 11.94 | 0.0 | -0.97 | -0.90 |
| L ankle pitch | 11 | 10 | 1.01 | 1.83 | 1.29 | 9.57 | 0.0 | 0.97 | 0.59 |
| L ankle roll | 13 | 10 | 0.41 | 0.98 | 0.87 | 9.57 | 0.0 | 0.64 | 0.64 |
| R hip roll | 2 | 10 | 0.63 | 0.88 | 1.85 | 11.94 | 0.0 | 0.52 | 0.14 |
| R hip yaw | 4 | 10 | 0.47 | 0.77 | 1.59 | 11.94 | 0.0 | 0.14 | 0.01 |
| R hip pitch | 6 | 10 | 1.19 | 1.62 | 2.25 | 11.94 | 0.0 | 0.83 | 0.09 |
| R knee pitch | 8 | 10 | 2.11 | 2.47 | 3.34 | 11.94 | 0.0 | -0.95 | -0.89 |
| R ankle pitch | 12 | 10 | 0.52 | 0.69 | 0.93 | 9.57 | 0.0 | -0.81 | -0.25 |
| R ankle roll | 14 | 10 | 0.54 | 0.78 | 1.02 | 9.57 | 0.0 | 0.73 | 0.31 |


버스 전압 (Vbus, 2 s마다 node별): 최소 24.78 V, 중앙 25.09 V, 최대 25.41 V, 표본 1163개

## 7. 멈추기 직전

마지막 2 s (0.2 s 간격 + 마지막 주기). 멈춘 이유: `stop requested`. 안전 정지를 일으킨 주기는 기록되지 않음 (기록 전에 멈춤).

| t s | 단계 | 기울기° | 앞 숙임° | 오른쪽° | 최대 |오차|° | 최대 |τ| N·m | 포화 관절 수 | 작업 ms | 명령 |
|---|---|---|---|---|---|---|---|---|---|
| 44.32 | 유지 | 0.1 | -0.0 | -0.1 | L knee pitch 1 | L knee pitch 2.5 | 0 | 8.2 | 0.00 0.00 0.00 |
| 44.52 | 유지 | 0.1 | -0.0 | -0.1 | L knee pitch 1 | L knee pitch 2.9 | 0 | 8.5 | 0.00 0.00 0.00 |
| 44.72 | 유지 | 0.1 | -0.1 | -0.1 | L knee pitch 1 | L knee pitch 2.0 | 0 | 9.7 | 0.00 0.00 0.00 |
| 44.92 | 유지 | 0.1 | -0.1 | -0.1 | L knee pitch 1 | L knee pitch 2.5 | 0 | 7.0 | 0.00 0.00 0.00 |
| 45.12 | 유지 | 0.1 | -0.1 | -0.1 | L knee pitch 1 | L knee pitch 3.4 | 0 | 8.8 | 0.00 0.00 0.00 |
| 45.32 | 유지 | 0.1 | -0.1 | -0.1 | L knee pitch 1 | L knee pitch 2.5 | 0 | 10.2 | 0.00 0.00 0.00 |
| 45.52 | 유지 | 0.1 | -0.1 | -0.1 | L knee pitch 1 | L knee pitch 2.9 | 0 | 10.4 | 0.00 0.00 0.00 |
| 45.72 | 유지 | 0.1 | -0.1 | -0.1 | L knee pitch 1 | L knee pitch 2.9 | 0 | 7.6 | 0.00 0.00 0.00 |
| 45.92 | 유지 | 0.1 | -0.0 | -0.1 | L knee pitch 1 | R knee pitch 2.4 | 0 | 7.6 | 0.00 0.00 0.00 |
| 46.12 | 유지 | 0.1 | -0.0 | -0.1 | L knee pitch 1 | L knee pitch 2.5 | 0 | 7.0 | 0.00 0.00 0.00 |
| 46.32 | 유지 | 0.1 | -0.0 | -0.0 | L knee pitch 1 | R knee pitch 2.2 | 0 | 6.5 | 0.00 0.00 0.00 |
| 46.32 | 유지 | 0.1 | -0.0 | -0.0 | L knee pitch 1 | R knee pitch 2.2 | 0 | 6.5 | 0.00 0.00 0.00 |

## 8. 이벤트·GUI 기록

events.txt
```
16:02:53.815 [npz -1.14 s] 시작 요청 (수동조작: real_clamp12_viblift 걷기 + real_clamp12_stopturn6 멈춤·서기·회전, 정책을 켜면 서기, 영점 가동범위 기반 팀 영점 (12-08), 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.6265, L hip yaw 부호 -1 영점 0.3061, L hip pitch 부호 -1 영점 2.6793, L knee pitch 부호 -1 영점 0.4682, L ankle pitch 부호 -1 영점 2.1250, L ankle roll 부호 -1 영점 1.2123, R hip roll 부호 -1 영점 -0.9103, R hip 
16:02:54.555 [npz -0.40 s] Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12_viblift, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
16:02:59.010 [npz +4.05 s] 서기 자세 도달, 유지 중 (발이 바닥에 닿으면 '정책 켜기')
16:03:41.794 [npz +46.82 s] 목표를 자른 주기 0 / 2318, 추종 오차 최대 1.4°, 버스 전압 최저 24.78 V (node 6)
16:03:41.796 [npz +46.84 s] 멈춤: GUI에서 0.5 s 동안 아무것도 안 옴
16:03:43.373 [npz +48.41 s] Radxa 기록 → logs/policy_walk_20261215_160253_real_clamp12_viblift+stopturn6_12Nm/real_walk.npz (1779 KB) + real_walk_io.npz
```

gui_log.txt 중 경고·Radxa 줄
```
    48.418 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261215_160253_real_clamp12_viblift-stopturn6_12Nm.npz', 'policy': 'real_clamp12_viblift', 'turn_policy': 'real_clamp12_stopturn6', 'stand_policy': 'turn', 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
    95.616 [CAN] ⚠ Radxa 감시: GUI 응답이 0.5 s 끊겨 모두 힘 풀기 (IDLE 24개)
    95.617 [CAN] [Radxa] [bridge] 모두 힘 풀기 (정책 멈춤: GUI에서 0.5 s 동안 아무것도 안 옴): IDLE 프레임 24개
    95.617 [CAN] [Radxa] [bridge] 모두 힘 풀기 (GUI에서 0.5 s 동안 아무것도 안 옴): IDLE 프레임 24개
    95.621 [CAN] [Radxa] stopped: stop requested; log -> /home/radxa/motor_bridge/logs/real_walk_20261215_160253_real_clamp12_viblift-stopturn6_12Nm.npz
    95.642 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'stopped', 'reason': 'GUI에서 0.5 s 동안 아무것도 안 옴', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261215_160253_real_clamp12_viblift-stopturn6_12Nm.npz', 'log_size': 1822318, 'io_log': '/home/radxa/motor_bridge/logs/real_walk_20261215_160253_real_clamp12_viblift-stopturn6_12Nm_io.npz', 'clamp_cycles': 0, 'sent': 2318, 'policy': 'real_clamp12_viblift', 'turn_policy': 'real_clamp12_stopturn6', 'track_err_max_deg': 1.4}
```

## 그림

![overview.png](overview.png)
![joints.png](joints.png)
![torque.png](torque.png)
![last_seconds.png](last_seconds.png)
