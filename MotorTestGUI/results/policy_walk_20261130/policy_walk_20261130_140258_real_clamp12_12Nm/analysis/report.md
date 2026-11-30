# 정책 보행 기록 분석: policy_walk_20261130_140258_real_clamp12_12Nm

## 한눈에

- ⚠ 드라이버 문제로 멈춤: driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']
- ⚠ 엔코더 정체 응답 136번 (정책 중 1.43 %). 5주기 연속이면 Radxa가 멈춤.
- ⚠ 정책 중 기울기 최대 11.5° (5° 넘은 시간 33 %). S3 통과 기준은 5° 안.
- ⚠ 정책 켜기 직전(발이 바닥에 닿은 서기 자세) IMU가 다리 기구학보다 앞 -6.6°, 오른쪽 +0.5° 기울어 있음 (학습 IMU 장착 기울기 ±2°). 수평계로 몸통 실제 기울기 확인 필요.
- ⚠ L hip pitch 토크가 학습 한계 12 N·m를 넘은 시간 8 % (최대 18.1 N·m; 학습 때는 12에서 잘림, 정책 주기마다 한 번).
- ⚠ 고주파 떨림 (목표의 8 Hz 위 성분): L hip roll 1.8° rms, R hip yaw 1.7° rms (절차서 '빠르게 떪': 속도 단위, vel_ff, 루프 지터, 게인).
- ⚠ Iq 명령이 학습 한계 12 N·m에 해당하는 전류(6512 11.94 A, 발목 9.57 A)를 넘음: L knee pitch 14.1 A, R hip pitch 15.1 A, R knee pitch 16.1 A. 드라이버 전류 한계는 18 A 그대로 (ODrive 0.5.1의 CAN 0x00F는 속도 한계만 바꿈); 목표 자르기는 정책 주기마다 한 번이라 주기 사이에는 넘을 수 있음 (학습도 같음).
- ℹ 엔코더 읽기가 8 ms 기다림 한도에 닿은 표본이 있습니다 (최대 9.1 ms).
- ℹ 유지(매단 상태) 중 몸통 기울기 앞 -2.0°, 오른쪽 +0.5°. 하네스 때문일 수도 있음. 바닥에 똑바로 세웠을 때도 2°를 넘으면 장착 기울기(학습 ±2°) 확인.
- ℹ 추종 오차 정지 기준(30°·0.5 s, 같은 주기 |보낸 목표 − 엔코더|): 최대 22.5° (L knee pitch), 30° 넘은 최장 0.00 s.
- ℹ Radxa가 목표를 자른 비율 (정책 중): R knee pitch 73 %, L hip pitch 72 %, R hip pitch 62 %, L knee pitch 47 %
- ℹ 정책 첫 목표가 서기 자세에서 최대 13.0° (L knee pitch). 이상적 관측의 기준 첫 목표는 최대 6.8°.
- ✓ 주기 최대 21.4 ms (30 ms 넘은 적 없음).
- ✓ S2: 유지 중 모든 관절이 서기 목표 1° 안 (최대 0.99°).

## 개요

- 폴더: `logs\policy_walk_20261130_140258_real_clamp12_12Nm`
- 파일: real_walk.npz, real_walk_io.npz, status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-11-30T14:02:58.817, 시작 명령: [0.4, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12 (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m (보낸 목표를 t_send·t_read 시각으로 맞춤 (2279/2279주기))
- 주기 2279개, 45.6 s: 이동 4.0 s → 유지 38.8 s → 정책 2.8 s
- Radxa 멈춘 이유 (npz): `driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']`
- GUI 이벤트: `멈춤: driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']`
- meta.json ↔ npz: 관절 순서 같음, 부호 차이 0, 영점 차이 0.00e+00 turn

## 1. 타이밍·통신

Radxa 루프 (npz): 주기 = 이웃한 주기 시작 간격, 작업 = 한 주기에서 읽기+정책+전송에 든 시간

| 단계 | 주기 수 | 주기 p50 ms | p99 | 최대 | >25 ms | >30 ms | >30 연속 | 작업 p50 ms | p99 | 최대 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동 | 199 | 20.00 | 20.16 | 20.98 | 0 | 0 | 0 | 8.22 | 13.98 | 15.65 |
| 유지 | 1939 | 20.00 | 20.63 | 21.42 | 0 | 0 | 0 | 8.29 | 13.23 | 16.01 |
| 정책 | 140 | 20.00 | 20.21 | 21.14 | 0 | 0 | 0 | 10.06 | 14.94 | 15.06 |


엔코더 정체 응답 (움직이는 중인데 값이 직전 주기와 완전히 같음 = 8 ms 안에 새 응답 못 받음, 지난 값 사용)

정체 응답이 있는 주기 109개, 그중 6개 넘는 관절이 한꺼번에 정체 (읽기를 통째로 놓침, 보통 Radxa 쪽 지연) 0개

| 관절 | node | 이동 | 유지 | 정책 | 연속 최대 |
|---|---|---|---|---|---|
| L hip roll | 1 | 0 | 11 | 0 | 1 |
| L hip yaw | 3 | 0 | 12 | 0 | 1 |
| L hip pitch | 5 | 0 | 8 | 0 | 1 |
| L knee pitch | 7 | 0 | 6 | 0 | 1 |
| L ankle pitch | 11 | 0 | 7 | 0 | 1 |
| L ankle roll | 13 | 0 | 13 | 0 | 1 |
| R hip roll | 2 | 0 | 12 | 4 | 4 |
| R hip yaw | 4 | 1 | 12 | 4 | 4 |
| R hip pitch | 6 | 0 | 7 | 4 | 4 |
| R knee pitch | 8 | 0 | 6 | 4 | 4 |
| R ankle pitch | 12 | 0 | 9 | 4 | 4 |
| R ankle roll | 14 | 1 | 7 | 4 | 4 |


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 40 | 5.62 | 7.48 | 8.05 | 2.65 | 5.78 | 5.90 | 0 |
| 유지 | 381 | 5.67 | 7.53 | 9.06 | 2.90 | 6.42 | 7.10 | 0 |
| 정책 | 29 | 6.00 | 8.24 | 8.24 | 3.20 | 27.72 | 36.40 | 5 |

## 2. IMU

| 단계 | 기울기 평균° | p95 | 최대 | 앞 숙임 평균° | 오른쪽 기울기 평균° | 중력 평균 (x y z) | 자이로 평균 °/s (x y z) | |자이로| p99 °/s |
|---|---|---|---|---|---|---|---|---|
| 이동 | 1.6 | 2.1 | 2.2 | 1.4 | 0.8 | 0.024 -0.014 -1.000 | 0.053 0.060 -0.951 | 3.3 3.5 4.1 |
| 유지 | 6.6 | 11.5 | 13.4 | -2.0 | 0.5 | -0.035 -0.008 -0.991 | -0.022 -0.343 -0.951 | 2.3 25.6 5.8 |
| 정책 | 4.1 | 9.9 | 11.5 | -2.8 | 0.2 | -0.049 -0.004 -0.996 | -0.071 4.559 -11.639 | 87.9 182.5 104.1 |


쿼터니언 크기 1.0000~1.0000. 앞으로 숙이면 중력 x > 0, 오른쪽으로 기울면 중력 y < 0 (절차서 4절). 이동·유지는 매단 상태라 몸통이 하네스에 따라 기울 수 있음.


자이로 ↔ 쿼터니언 변화 (같은 축이면 상관·기울기 > 0; 걸을 때는 표본 시각 차이로 0.7–0.9도 정상. 축 혼동·부호 오류 점검용)

| 축 | 쿼터니언 각속도 표준편차 rad/s | 상관 | 기울기 (자이로/쿼터니언) |
|---|---|---|---|
| x | 0.140 | 0.905 | 0.84 |
| y | 0.456 | 0.980 | 0.94 |
| z | 0.150 | 0.983 | 0.94 |


IMU ↔ 다리 기구학: 디딤발 발바닥이 바닥에 평평하다고 보고 관절 각(MJCF)으로 계산한 몸통 기울기와 IMU를 비교. 서기 자세는 hip+knee+ankle pitch 합이 0이라 발이 평평하면 몸통이 수직. 차이가 일정하면 IMU 장착(또는 가속도계) 기울기, 영점 오차 합, 발이 평평하지 않음(하네스가 몸통을 당김) 중 하나. 발이 바닥에 닿아 체중이 실렸을 때만 의미.

| 구간 | IMU 앞° | 기구학 앞° | 차이° | IMU 오른쪽° | 기구학 오른쪽° | 차이° |
|---|---|---|---|---|---|---|
| 유지 마지막 3 s (정책 켜기 직전) | -11.5 | -4.9 | -6.6 | 0.2 | -0.2 | 0.5 |
| 정책 | -2.8 | 0.2 | -3.1 | 0.2 | -1.9 | 2.1 |

## 3. 서기 자세 (S2)

시작 자세 (첫 주기, deg): L hip roll +1.9, L hip yaw +2.4, L hip pitch -0.0, L knee pitch -1.9, L ankle pitch +0.4, L ankle roll -0.5, R hip roll +0.6, R hip yaw +2.3, R hip pitch +0.0, R knee pitch +2.0, R ankle pitch +0.0, R ankle roll -1.0

유지 구간 4.5~42.8 s (1914주기, 유지 시작 0.5 s 뒤부터). 목표−실제 = 서기 자세 − 엔코더 (드라이버 PD가 남긴 오차), τ = Kp·오차 − Kd·속도

| 관절 | 서기 목표° | 실제 평균° | 목표−실제 평균° | 표준편차° | PD 토크 평균 N·m | 좌우 합° (L+R) |
|---|---|---|---|---|---|---|
| L hip roll | 0.00 | -0.02 | 0.02 | 0.12 | 0.05 | 0.01 |
| L hip yaw | 0.00 | 0.13 | -0.13 | 0.12 | -0.22 | -0.02 |
| L hip pitch | 14.08 | 13.87 | 0.21 | 0.35 | 0.38 | -0.04 |
| L knee pitch | -22.92 | -23.91 | 0.99 | 0.87 | 1.74 | -0.11 |
| L ankle pitch | 8.84 | 8.54 | 0.29 | 1.34 | 0.37 | -0.20 |
| L ankle roll | 0.00 | -0.23 | 0.23 | 0.06 | 0.29 | -0.30 |
| R hip roll | 0.00 | 0.03 | -0.03 | 0.18 | -0.05 |  |
| R hip yaw | 0.00 | -0.15 | 0.15 | 0.12 | 0.28 |  |
| R hip pitch | -14.08 | -13.91 | -0.17 | 0.56 | -0.30 |  |
| R knee pitch | 22.92 | 23.79 | -0.88 | 0.97 | -1.54 |  |
| R ankle pitch | -8.84 | -8.74 | -0.10 | 1.50 | -0.12 |  |
| R ankle roll | 0.00 | -0.07 | 0.07 | 0.07 | 0.10 |  |


좌우 합: 오른쪽 관절은 왼쪽의 거울(부호 반대)이라 대칭이면 0. 최대 0.30°.

이동 끝 (서기 목표 도달 직후) 목표−실제°: L hip roll -0.2, L hip yaw -0.4, L hip pitch +0.8, L knee pitch -0.7, L ankle pitch +0.5, L ankle roll +0.3, R hip roll -0.3, R hip yaw -0.2, R hip pitch -0.6, R knee pitch +0.8, R ankle pitch -0.3, R ankle roll +0.1

## 4. 관절 (정책 중)

정책 real_clamp12, 정책 중 (첫 주기 제외). 오차 = 직전 목표 − 지금 실제 (deg), τ = 드라이버 PD 토크 추정 (N·m, 드라이버 전류 한계 18 A로 자름; 학습 한계는 12 N·m). 시뮬 보행: 오차 p99 19°, 최대 약 27°, 12° 초과 최장 0.28 s, 관절 속도 최대 11 rad/s.

목표 자르기 기록이 있어 오차·τ는 드라이버로 보낸(자른) 목표로 계산. '12 N·m 넘음'은 자른 뒤에도 주기 사이에 남은 초과 (20 ms 사이 관절이 움직여서). 잘린 양 = 정책 목표 − 보낸 목표.

| 관절 | 범위° | MJCF 끝까지 여유° | |오차| p95 | p99 | 최대 | 12° 초과 최장 s | |τ| p95 | 12 N·m 넘음 % | 12 N·m 넘음 최장 s | |q̇| 최대 rad/s | 정체 응답 | 목표 잘림 % | 잘린 양 최대° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L hip roll | +0~+8 | 10.0 | 4.4 | 8.1 | 10.3 | 0.00 | 3.67 | 0.0 | 0.00 | 1.8 | 0 | 1.4 | 0.3 |
| L hip yaw | -5~+2 | 28.9 | 7.0 | 8.7 | 11.9 | 0.00 | 4.52 | 0.0 | 0.00 | 2.5 | 0 | 2.9 | 3.6 |
| L hip pitch | +4~+25 | 60.2 | 14.0 | 15.2 | 16.4 | 0.10 | 12.99 | 7.9 | 0.04 | 2.8 | 0 | 71.9 | 32.4 |
| L knee pitch | -39~-10 | 10.4 | 14.6 | 18.2 | 18.7 | 0.06 | 9.73 | 1.4 | 0.02 | 3.7 | 0 | 46.8 | 17.1 |
| L ankle pitch | +1~+22 | 7.9 | 11.9 | 14.2 | 15.8 | 0.04 | 7.51 | 0.0 | 0.00 | 4.6 | 0 | 7.9 | 7.0 |
| L ankle roll | -3~+5 | 9.8 | 4.4 | 5.5 | 6.6 | 0.00 | 3.64 | 0.0 | 0.00 | 1.7 | 0 | 0.0 | 0.0 |
| R hip roll | -7~+0 | 9.5 | 6.9 | 8.7 | 12.0 | 0.00 | 4.08 | 0.0 | 0.00 | 2.1 | 4 | 5.8 | 2.8 |
| R hip yaw | -6~+0 | 33.6 | 4.4 | 7.3 | 10.1 | 0.00 | 3.38 | 0.0 | 0.00 | 2.3 | 4 | 1.4 | 2.0 |
| R hip pitch | -24~-11 | 67.1 | 11.7 | 13.2 | 13.8 | 0.04 | 11.57 | 2.9 | 0.02 | 2.0 | 4 | 61.9 | 21.3 |
| R knee pitch | +17~+35 | 17.2 | 12.7 | 15.5 | 17.3 | 0.08 | 11.73 | 2.9 | 0.02 | 3.6 | 4 | 72.7 | 29.8 |
| R ankle pitch | -20~-1 | 9.6 | 9.0 | 11.4 | 13.9 | 0.02 | 6.31 | 0.0 | 0.00 | 5.1 | 4 | 3.6 | 3.8 |
| R ankle roll | -7~+3 | 7.5 | 4.2 | 5.1 | 5.7 | 0.00 | 3.15 | 0.0 | 0.00 | 1.6 | 4 | 0.0 | 0.0 |


관절 속도 (ODrive vel_estimate) ↔ 위치 차분 상관: L hip roll 0.94, L hip yaw 0.98, L hip pitch 0.97, L knee pitch 0.98, L ankle pitch 0.97, L ankle roll 0.93, R hip roll 0.94, R hip yaw 0.92, R hip pitch 0.97, R knee pitch 0.96, R ankle pitch 0.93, R ankle roll 0.96

## 5. 정책 입력·출력

관측 조립 점검 (기록된 값끼리 비교)

| 항목 | 최대 차이 | 결과 |
|---|---|---|
| 명령 0–2 | 0.0e+00 | 같음 |
| 각속도 3–5 | 0.0e+00 | 같음 |
| 중력 6–8 | 3.0e-08 | 같음 |
| 관절 각 9–20 | 3.5e-08 | 같음 |
| 관절 속도 21–32 | 1.8e-07 | 같음 |
| 직전 행동 33–44 | 0.0e+00 | 같음 |
| 목표 = 서기 + 0.25·clip(행동) | 3.6e-08 | 같음 |
| 정책 재생 (PC numpy) vs Radxa 행동 | 7.2e-07 | 같음 |


정책 첫 주기 (t = 42.78 s): 중력 [-0.2, -0.004, -0.98], 각속도 rad/s [0.003, -0.002, -0.018], 관절 − 서기 최대 2.1°, 명령 [0.3, 0.0, 0.0]

첫 목표 − 서기 자세 (deg): L hip roll +3.0, L hip yaw -1.9, L hip pitch +2.8, L knee pitch +13.0, L ankle pitch +5.3, L ankle roll +1.9, R hip roll -1.7, R hip yaw +0.5, R hip pitch -3.0, R knee pitch -11.7, R ankle pitch -6.0, R ankle roll -1.5


행동 (정책 출력, 배율 전) 140주기. 진동수 = 목표의 주 성분 (0.3–5 Hz), 8 Hz 넘는 비율 = 떨림 지표, Δa/a = 이웃 주기 차이의 표준편차 ÷ 행동 표준편차 (1 Hz 부드러운 움직임 ≈ 0.13, 번갈아 튀면 ≈ 2)

| 관절 | |a| p50 | p99 | 최대 | ±20 잘림 % | 목표−서기 최대° | 주 진동수 Hz | 8 Hz 넘는 비율 | Δa/a |
|---|---|---|---|---|---|---|---|---|
| L hip roll | 0.38 | 0.92 | 1.10 | 0.0 | 15.8 | 1.43 | 0.38 | 0.87 |
| L hip yaw | 0.22 | 0.69 | 0.91 | 0.0 | 13.0 | 1.79 | 0.08 | 0.72 |
| L hip pitch | 1.04 | 2.40 | 2.96 | 0.0 | 42.3 | 2.50 | 0.03 | 0.70 |
| L knee pitch | 0.46 | 2.48 | 2.62 | 0.0 | 37.5 | 1.43 | 0.11 | 0.58 |
| L ankle pitch | 0.55 | 1.24 | 1.31 | 0.0 | 18.7 | 1.43 | 0.15 | 0.79 |
| L ankle roll | 0.16 | 0.52 | 0.56 | 0.0 | 8.0 | 1.79 | 0.17 | 0.74 |
| R hip roll | 0.23 | 0.91 | 1.30 | 0.0 | 18.6 | 1.79 | 0.26 | 0.85 |
| R hip yaw | 0.20 | 0.78 | 0.89 | 0.0 | 12.8 | 1.79 | 0.42 | 0.89 |
| R hip pitch | 0.69 | 1.95 | 2.21 | 0.0 | 31.6 | 2.86 | 0.06 | 0.76 |
| R knee pitch | 0.85 | 2.79 | 2.86 | 0.0 | 41.0 | 3.93 | 0.12 | 0.71 |
| R ankle pitch | 0.42 | 1.14 | 1.24 | 0.0 | 17.8 | 0.36 | 0.06 | 0.73 |
| R ankle roll | 0.18 | 0.63 | 0.74 | 0.0 | 10.5 | 1.43 | 0.13 | 0.62 |


정책 구간 1개 (주파수 분석은 가장 긴 구간 42.8~45.6 s)

| # | 시작 t s | 길이 s | 명령 | 켤 때 앞 숙임° | 앞 숙임 평균° (0.5 s 뒤) | 최대 기울기° | 첫 목표−서기 최대° | 끝 |
|---|---|---|---|---|---|---|---|---|
| 1 | 42.8 | 2.8 | 0.30 0.00 0.00 | -11.5 | -1.8 | 11.5 | 13.0 | 기록 끝 (driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']) |


명령 구간 (속도 측정이 없어 vx는 영상으로 확인; 회전은 자이로 z로 비교 가능, 시뮬 0.8 → 0.85 rad/s)

| t s | 길이 s | 명령 vx vy wz | 자이로 z 평균 rad/s | 기울기 평균° | 최대° | 앞 숙임 평균° | 오른쪽 기울기 평균° |
|---|---|---|---|---|---|---|---|
| 42.8~45.6 | 2.8 | 0.30 0.00 0.00 | -0.203 | 4.1 | 11.5 | -2.8 | 0.2 |

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: 엔코더 응답 14162개가 npz 값과 정확히 일치 → t_npz = t_gui − 2371.043 s (차이 p5–p95 -3~+14 ms)


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| 0.06 | CLOSED_LOOP_CONTROL | 0 | 12개: R ankle pitch, L hip yaw, L hip pitch, L knee pitch, L hip roll, R hip roll, R hip yaw, R hip pitch, R knee pitch, L ankle pitch, L ankle roll, R ankle roll |
| 45.65 | IDLE | 0 | 6개: L hip pitch, L knee pitch, L hip yaw, L ankle pitch, L hip roll, L ankle roll |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 10 | 4.21 | 5.72 | 8.58 | 11.94 | 0.0 | 0.52 | 0.46 |
| L hip yaw | 3 | 10 | 5.85 | 6.00 | 8.91 | 11.94 | 0.0 | 0.92 | 0.62 |
| L hip pitch | 5 | 10 | 11.31 | 13.67 | 12.24 | 11.94 | 7.1 | 0.99 | 0.89 |
| L knee pitch | 7 | 10 | 11.25 | 13.00 | 14.14 | 11.94 | 17.9 | -1.04 | -0.93 |
| L ankle pitch | 11 | 10 | 6.08 | 6.77 | 6.62 | 9.57 | 0.0 | 0.92 | 0.92 |
| L ankle roll | 13 | 10 | 2.45 | 3.16 | 4.47 | 9.57 | 0.0 | 0.77 | 0.70 |
| R hip roll | 2 | 10 | 3.59 | 8.10 | 9.94 | 11.94 | 0.0 | 1.17 | 0.64 |
| R hip yaw | 4 | 10 | 2.47 | 2.54 | 12.09 | 11.94 | 3.7 | 0.63 | 0.55 |
| R hip pitch | 6 | 50 | 11.40 | 13.04 | 15.08 | 11.94 | 13.2 | 0.93 | 0.84 |
| R knee pitch | 8 | 10 | 13.27 | 13.80 | 16.14 | 11.94 | 29.6 | -0.86 | -0.69 |
| R ankle pitch | 12 | 10 | 4.70 | 6.09 | 8.41 | 9.57 | 0.0 | -0.91 | -0.86 |
| R ankle roll | 14 | 10 | 1.96 | 3.06 | 2.74 | 9.57 | 0.0 | 0.90 | 0.84 |


버스 전압 (Vbus, 2 s마다 node별): 최소 24.05 V, 중앙 24.46 V, 최대 24.68 V, 표본 1110개

## 7. 멈추기 직전

마지막 2 s (0.2 s 간격 + 마지막 주기). 멈춘 이유: `driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']`. 안전 정지를 일으킨 주기는 기록되지 않음 (기록 전에 멈춤).

| t s | 단계 | 기울기° | 앞 숙임° | 오른쪽° | 최대 |오차|° | 최대 |τ| N·m | 포화 관절 수 | 작업 ms | 명령 |
|---|---|---|---|---|---|---|---|---|---|
| 43.56 | 정책 | 4.5 | -4.5 | -0.2 | R knee pitch 11 | R hip pitch 4.4 | 0 | 11.2 | 0.30 0.00 0.00 |
| 43.76 | 정책 | 6.4 | -6.3 | 1.2 | R hip pitch 12 | R hip pitch 13.5 | 1 | 12.9 | 0.30 0.00 0.00 |
| 43.96 | 정책 | 3.7 | -3.7 | -0.8 | L hip pitch 10 | L knee pitch 9.8 | 0 | 11.1 | 0.30 0.00 0.00 |
| 44.16 | 정책 | 3.0 | -2.3 | -1.9 | L knee pitch 10 | R hip roll 3.7 | 0 | 10.8 | 0.30 0.00 0.00 |
| 44.36 | 정책 | 2.4 | 2.1 | 1.1 | L knee pitch 9 | L hip pitch 5.2 | 0 | 13.3 | 0.30 0.00 0.00 |
| 44.56 | 정책 | 3.0 | 2.8 | 1.2 | L hip pitch 13 | L hip pitch 8.6 | 0 | 11.0 | 0.30 0.00 0.00 |
| 44.76 | 정책 | 0.6 | 0.5 | 0.4 | L knee pitch 15 | L ankle pitch 6.6 | 0 | 12.1 | 0.30 0.00 0.00 |
| 44.96 | 정책 | 5.6 | -4.5 | 3.4 | R hip pitch 9 | R knee pitch 7.0 | 0 | 11.1 | 0.30 0.00 0.00 |
| 45.16 | 정책 | 5.9 | -5.8 | -0.7 | R knee pitch 12 | L hip pitch 15.6 | 1 | 10.9 | 0.30 0.00 0.00 |
| 45.36 | 정책 | 3.1 | -3.1 | 0.3 | R hip pitch 11 | L knee pitch 6.5 | 0 | 11.7 | 0.30 0.00 0.00 |
| 45.56 | 정책 | 1.7 | -1.7 | 0.1 | L knee pitch 11 | R hip pitch 12.0 | 1 | 13.4 | 0.30 0.00 0.00 |
| 45.56 | 정책 | 1.7 | -1.7 | 0.1 | L knee pitch 11 | R hip pitch 12.0 | 1 | 13.4 | 0.30 0.00 0.00 |

## 8. 이벤트·GUI 기록

events.txt
```
14:02:58.820 [npz -0.19 s] 시작 요청 (정책 real_clamp12, 앞으로 0.40 m/s, 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.6736, L hip yaw 부호 -1 영점 0.3561, L hip pitch 부호 -1 영점 3.8332, L knee pitch 부호 -1 영점 -4.4855, L ankle pitch 부호 -1 영점 2.1780, L ankle roll 부호 -1 영점 0.2597, R hip roll 부호 -1 영점 1.0917, R hip yaw 부호 -1 영점 1.2973, R hip pitch 부호 -1 영점 -3.5034, R knee pitch 부호 -1 
14:02:58.899 [npz -0.11 s] Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
14:03:00.549 [npz +1.54 s] 앞으로 걷는 속도 0.35 m/s
14:03:01.030 [npz +2.02 s] 앞으로 걷는 속도 0.30 m/s
14:03:03.094 [npz +4.09 s] 서기 자세 도달, 유지 중 (발이 바닥에 닿으면 '정책 켜기')
14:03:41.782 [npz +42.77 s] 정책 켜기 (발이 바닥에 닿음, IMU 앞 숙임 -11.5° 오른쪽 +0.2°)
14:03:41.869 [npz +42.86 s] 정책 보행 시작
14:03:44.783 [npz +45.78 s] 목표를 자른 주기 137 / 2281, 추종 오차 최대 22.5°, 버스 전압 최저 24.05 V (node 6)
14:03:44.783 [npz +45.78 s] 멈춤: driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']
14:03:45.689 [npz +46.68 s] Radxa 기록 → logs/policy_walk_20261130_140258_real_clamp12_12Nm/real_walk.npz (1751 KB) + real_walk_io.npz
```

gui_log.txt 중 경고·Radxa 줄
```
  2370.936 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261130_140258_real_clamp12_12Nm.npz', 'policy': 'real_clamp12', 'turn_policy': None, 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
  2416.734 [CAN] [Radxa] stopped: driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']; log -> /home/radxa/motor_bridge/logs/real_walk_20261130_140258_real_clamp12_12Nm.npz
  2416.819 [GUI] 정책 보행: 멈춤: driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']
  2416.820 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'stopped', 'reason': "driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']", 'log': '/home/radxa/motor_bridge/logs/real_walk_20261130_140258_real_clamp12_12Nm.npz', 'log_size': 1793634, 'io_log': '/home/radxa/motor_bridge/logs/real_walk_20261130_140258_real_clamp12_12Nm_io.npz', 'clamp_cycles': 137, 'sent': 2281, 'policy': 'real_clamp12', 'turn_policy': None, 'track_err_max_deg': 22.5}
```

## 그림

![overview.png](overview.png)
![joints.png](joints.png)
![torque.png](torque.png)
![last_seconds.png](last_seconds.png)
![spectrum.png](spectrum.png)
