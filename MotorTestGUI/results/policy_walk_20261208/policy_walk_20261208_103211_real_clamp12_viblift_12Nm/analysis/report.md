# 정책 보행 기록 분석: policy_walk_20261208_103211_real_clamp12_viblift_12Nm

## 한눈에

- ⚠ 드라이버 문제로 멈춤: driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']
- ⚠ 엔코더 정체 응답 109번 (정책 중 2.26 %). 5주기 연속이면 Radxa가 멈춤.
- ⚠ 정책 중 기울기 최대 12.0° (5° 넘은 시간 50 %). S3 통과 기준은 5° 안.
- ⚠ S2: 서기 자세 목표와 1° 넘게 차이: R knee pitch -1.1° (마찰 0.36 N·m ≈ 0.2°, 다리 무게 포함).
- ℹ IMU 쿼터니언이 직전 주기와 같은 주기 2번 (연속 최대 1). imu_reader가 멈칫한 것.
- ℹ 엔코더 읽기가 8 ms 기다림 한도에 닿은 표본이 있습니다 (최대 8.2 ms).
- ℹ 추종 오차 정지 기준(30°·0.5 s, 같은 주기 |보낸 목표 − 엔코더|): 최대 20.2° (R hip pitch), 30° 넘은 최장 0.00 s.
- ℹ Radxa가 목표를 자른 비율 (정책 중): L knee pitch 17 %, R knee pitch 16 %, R hip pitch 6 %, R ankle pitch 3 %
- ✓ 주기 최대 27.2 ms (30 ms 넘은 적 없음).

## 개요

- 폴더: `logs\policy_walk_20261208_103211_real_clamp12_viblift_12Nm`
- 파일: real_walk.npz, real_walk_io.npz, status.csv, events.txt, meta.json, gui_frames.csv, gui_log.txt
- 시작: 2026-12-08T10:32:11.018, 시작 명령: [0.1, 0.0, 0.0], IMU 축: ['+y', '-x', '+z']
- 정책: real_clamp12_viblift (학습에 넣은 자르기 12 N·m), 정지 기준: {'tilt_deg': 30.0, 'track_deg': 30.0, 'track_s': 0.5, 'vbus_v': 21.5, 'lean_ok_deg': 2.0}
- 토크: 드라이버 전류 한계 18 A (CAN으로 못 바꿈). Radxa 목표 자르기: radxa_target 12.0 N·m (보낸 목표를 t_send·t_read 시각으로 맞춤 (1140/1140주기))
- 주기 1140개, 22.8 s: 이동 4.0 s → 유지 15.1 s → 정책 3.7 s
- Radxa 멈춘 이유 (npz): `driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']`
- GUI 이벤트: `멈춤: driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']`
- meta.json ↔ npz: 관절 순서 같음, 부호 차이 0, 영점 차이 0.00e+00 turn

## 1. 타이밍·통신

Radxa 루프 (npz): 주기 = 이웃한 주기 시작 간격, 작업 = 한 주기에서 읽기+정책+전송에 든 시간

| 단계 | 주기 수 | 주기 p50 ms | p99 | 최대 | >25 ms | >30 ms | >30 연속 | 작업 p50 ms | p99 | 최대 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동 | 199 | 20.00 | 20.76 | 21.05 | 0 | 0 | 0 | 7.97 | 11.94 | 13.31 |
| 유지 | 756 | 20.00 | 20.72 | 21.33 | 0 | 0 | 0 | 8.19 | 13.25 | 14.94 |
| 정책 | 184 | 20.00 | 20.74 | 27.23 | 1 | 0 | 0 | 9.84 | 16.65 | 17.30 |


엔코더 정체 응답 (움직이는 중인데 값이 직전 주기와 완전히 같음 = 8 ms 안에 새 응답 못 받음, 지난 값 사용)

정체 응답이 있는 주기 66개, 그중 6개 넘는 관절이 한꺼번에 정체 (읽기를 통째로 놓침, 보통 Radxa 쪽 지연) 0개

| 관절 | node | 이동 | 유지 | 정책 | 연속 최대 |
|---|---|---|---|---|---|
| L hip roll | 1 | 0 | 7 | 0 | 1 |
| L hip yaw | 3 | 1 | 4 | 0 | 2 |
| L hip pitch | 5 | 0 | 6 | 0 | 1 |
| L knee pitch | 7 | 0 | 3 | 0 | 1 |
| L ankle pitch | 11 | 0 | 2 | 0 | 1 |
| L ankle roll | 13 | 0 | 7 | 0 | 1 |
| R hip roll | 2 | 2 | 5 | 8 | 4 |
| R hip yaw | 4 | 0 | 1 | 8 | 4 |
| R hip pitch | 6 | 0 | 5 | 8 | 4 |
| R knee pitch | 8 | 0 | 6 | 8 | 4 |
| R ankle pitch | 12 | 0 | 3 | 9 | 4 |
| R ankle roll | 14 | 1 | 6 | 9 | 4 |


GUI가 받은 상태 (status.csv, 10 Hz 표본): 엔코더 12개 읽기 시간, 정책이 쓴 IMU 값의 나이

| 단계 | 표본 | 읽기 p50 ms | p99 | 최대 | IMU 나이 p50 ms | p99 | 최대 | 놓침 연속 최대 |
|---|---|---|---|---|---|---|---|---|
| 이동 | 40 | 5.47 | 6.34 | 6.36 | 3.20 | 6.13 | 6.40 | 0 |
| 유지 | 149 | 5.74 | 7.15 | 7.49 | 2.90 | 6.61 | 7.00 | 0 |
| 정책 | 37 | 5.86 | 8.23 | 8.23 | 3.10 | 6.39 | 6.50 | 5 |

## 2. IMU

| 단계 | 기울기 평균° | p95 | 최대 | 앞 숙임 평균° | 오른쪽 기울기 평균° | 중력 평균 (x y z) | 자이로 평균 °/s (x y z) | |자이로| p99 °/s |
|---|---|---|---|---|---|---|---|---|
| 이동 | 0.6 | 1.0 | 1.1 | -0.3 | 0.3 | -0.005 -0.005 -1.000 | 0.302 0.263 0.255 | 3.1 3.5 6.0 |
| 유지 | 1.5 | 1.9 | 2.0 | -0.6 | 1.0 | -0.011 -0.017 -1.000 | 0.014 -0.101 0.155 | 3.1 5.7 6.3 |
| 정책 | 5.8 | 10.4 | 12.0 | 4.4 | 1.4 | 0.076 -0.024 -0.994 | -0.129 1.881 -2.242 | 68.5 65.6 68.1 |


쿼터니언 크기 1.0000~1.0000. 앞으로 숙이면 중력 x > 0, 오른쪽으로 기울면 중력 y < 0 (절차서 4절). 이동·유지는 매단 상태라 몸통이 하네스에 따라 기울 수 있음.


자이로 ↔ 쿼터니언 변화 (같은 축이면 상관·기울기 > 0; 걸을 때는 표본 시각 차이로 0.7–0.9도 정상. 축 혼동·부호 오류 점검용)

| 축 | 쿼터니언 각속도 표준편차 rad/s | 상관 | 기울기 (자이로/쿼터니언) |
|---|---|---|---|
| x | 0.127 | 0.875 | 0.86 |
| y | 0.186 | 0.933 | 0.83 |
| z | 0.146 | 0.977 | 0.96 |


IMU ↔ 다리 기구학: 디딤발 발바닥이 바닥에 평평하다고 보고 관절 각(MJCF)으로 계산한 몸통 기울기와 IMU를 비교. 서기 자세는 hip+knee+ankle pitch 합이 0이라 발이 평평하면 몸통이 수직. 차이가 일정하면 IMU 장착(또는 가속도계) 기울기, 영점 오차 합, 발이 평평하지 않음(하네스가 몸통을 당김) 중 하나. 발이 바닥에 닿아 체중이 실렸을 때만 의미.

| 구간 | IMU 앞° | 기구학 앞° | 차이° | IMU 오른쪽° | 기구학 오른쪽° | 차이° |
|---|---|---|---|---|---|---|
| 유지 마지막 3 s (정책 켜기 직전) | -1.2 | -2.6 | 1.4 | 1.0 | 0.3 | 0.7 |
| 정책 | 4.4 | -1.7 | 6.0 | 1.4 | 0.4 | 1.0 |

## 3. 서기 자세 (S2)

시작 자세 (첫 주기, deg): L hip roll +0.1, L hip yaw -0.0, L hip pitch +0.0, L knee pitch -2.2, L ankle pitch -0.4, L ankle roll +0.4, R hip roll -0.2, R hip yaw +0.3, R hip pitch +0.6, R knee pitch +2.4, R ankle pitch +0.5, R ankle roll -0.1

유지 구간 4.5~19.1 s (730주기, 유지 시작 0.5 s 뒤부터). 목표−실제 = 서기 자세 − 엔코더 (드라이버 PD가 남긴 오차), τ = Kp·오차 − Kd·속도

| 관절 | 서기 목표° | 실제 평균° | 목표−실제 평균° | 표준편차° | PD 토크 평균 N·m | 좌우 합° (L+R) |
|---|---|---|---|---|---|---|
| L hip roll | 0.00 | 0.12 | -0.12 | 0.03 | -0.20 | -0.05 |
| L hip yaw | 0.00 | -0.03 | 0.03 | 0.00 | 0.04 | -0.00 |
| L hip pitch | 14.08 | 13.83 | 0.25 | 0.07 | 0.43 | 0.30 |
| L knee pitch | -22.92 | -23.73 | 0.81 | 0.45 | 1.44 | 0.31 |
| L ankle pitch | 8.84 | 8.26 | 0.58 | 0.14 | 0.72 | 0.02 |
| L ankle roll | 0.00 | 0.43 | -0.43 | 0.00 | -0.53 | 0.59 |
| R hip roll | 0.00 | -0.16 | 0.16 | 0.01 | 0.29 |  |
| R hip yaw | 0.00 | 0.03 | -0.03 | 0.06 | -0.05 |  |
| R hip pitch | -14.08 | -13.53 | -0.55 | 0.09 | -0.97 |  |
| R knee pitch | 22.92 | 24.04 | -1.12 | 0.57 | -1.98 |  |
| R ankle pitch | -8.84 | -8.24 | -0.60 | 0.08 | -0.75 |  |
| R ankle roll | 0.00 | 0.16 | -0.16 | 0.12 | -0.20 |  |


좌우 합: 오른쪽 관절은 왼쪽의 거울(부호 반대)이라 대칭이면 0. 최대 0.59°.

이동 끝 (서기 목표 도달 직후) 목표−실제°: L hip roll -0.1, L hip yaw +0.0, L hip pitch +0.8, L knee pitch -0.8, L ankle pitch +0.6, L ankle roll -0.4, R hip roll +0.2, R hip yaw -0.2, R hip pitch -0.9, R knee pitch +0.8, R ankle pitch -0.6, R ankle roll +0.1

## 4. 관절 (정책 중)

정책 real_clamp12_viblift, 정책 중 (첫 주기 제외). 오차 = 직전 목표 − 지금 실제 (deg), τ = 드라이버 PD 토크 추정 (N·m, 드라이버 전류 한계 18 A로 자름; 학습 한계는 12 N·m). 시뮬 보행: 오차 p99 19°, 최대 약 27°, 12° 초과 최장 0.28 s, 관절 속도 최대 11 rad/s.

목표 자르기 기록이 있어 오차·τ는 드라이버로 보낸(자른) 목표로 계산. '12 N·m 넘음'은 자른 뒤에도 주기 사이에 남은 초과 (20 ms 사이 관절이 움직여서). 잘린 양 = 정책 목표 − 보낸 목표.

| 관절 | 범위° | MJCF 끝까지 여유° | |오차| p95 | p99 | 최대 | 12° 초과 최장 s | |τ| p95 | 12 N·m 넘음 % | 12 N·m 넘음 최장 s | |q̇| 최대 rad/s | 정체 응답 | 목표 잘림 % | 잘린 양 최대° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L hip roll | -1~+3 | 8.5 | 2.4 | 5.5 | 5.7 | 0.00 | 2.55 | 0.0 | 0.00 | 1.0 | 0 | 0.0 | 0.0 |
| L hip yaw | -1~+2 | 32.4 | 2.3 | 3.1 | 3.5 | 0.00 | 3.15 | 0.0 | 0.00 | 0.6 | 0 | 0.0 | 0.0 |
| L hip pitch | +0~+25 | 56.5 | 12.2 | 13.5 | 16.0 | 0.08 | 4.23 | 0.0 | 0.00 | 3.7 | 0 | 1.6 | 1.2 |
| L knee pitch | -46~-19 | 18.6 | 14.3 | 16.1 | 16.3 | 0.08 | 5.36 | 0.0 | 0.00 | 3.6 | 0 | 16.9 | 5.5 |
| L ankle pitch | +8~+22 | 7.9 | 7.3 | 8.2 | 9.4 | 0.00 | 7.00 | 0.0 | 0.00 | 2.9 | 0 | 0.0 | 0.0 |
| L ankle roll | -4~+3 | 10.6 | 3.1 | 4.6 | 5.0 | 0.00 | 2.60 | 0.0 | 0.00 | 0.9 | 0 | 0.0 | 0.0 |
| R hip roll | -0~+4 | 5.9 | 1.9 | 2.6 | 3.4 | 0.00 | 2.43 | 0.0 | 0.00 | 0.8 | 8 | 0.0 | 0.0 |
| R hip yaw | -2~+2 | 31.8 | 1.9 | 4.1 | 5.8 | 0.00 | 2.32 | 0.0 | 0.00 | 1.1 | 8 | 0.0 | 0.0 |
| R hip pitch | -28~-2 | 58.0 | 13.2 | 15.8 | 16.7 | 0.06 | 5.48 | 0.0 | 0.00 | 3.9 | 8 | 6.0 | 2.9 |
| R knee pitch | +20~+52 | 19.6 | 13.8 | 17.7 | 17.7 | 0.10 | 5.42 | 2.7 | 0.08 | 3.4 | 8 | 15.8 | 12.7 |
| R ankle pitch | -24~-8 | 6.4 | 7.4 | 9.2 | 10.3 | 0.00 | 6.81 | 0.0 | 0.00 | 3.2 | 9 | 2.7 | 5.8 |
| R ankle roll | -2~+7 | 7.8 | 3.6 | 6.2 | 8.1 | 0.00 | 2.83 | 0.0 | 0.00 | 1.4 | 9 | 0.0 | 0.0 |


관절 속도 (ODrive vel_estimate) ↔ 위치 차분 상관: L hip roll 0.95, L hip yaw 0.94, L hip pitch 1.00, L knee pitch 0.99, L ankle pitch 0.96, L ankle roll 0.95, R hip roll 0.90, R hip yaw 0.89, R hip pitch 0.98, R knee pitch 0.94, R ankle pitch 0.94, R ankle roll 0.88

## 5. 정책 입력·출력

관측 조립 점검 (기록된 값끼리 비교)

| 항목 | 최대 차이 | 결과 |
|---|---|---|
| 명령 0–2 | 0.0e+00 | 같음 |
| 각속도 3–5 | 0.0e+00 | 같음 |
| 중력 6–8 | 2.9e-08 | 같음 |
| 관절 각 9–20 | 3.6e-08 | 같음 |
| 관절 속도 21–32 | 1.1e-07 | 같음 |
| 직전 행동 33–44 | 0.0e+00 | 같음 |
| 목표 = 서기 + 0.25·clip(행동) | 3.6e-08 | 같음 |
| 정책 재생 (PC numpy) vs Radxa 행동 | 4.2e-07 | 같음 |


정책 첫 주기 (t = 19.12 s): 중력 [-0.021, -0.018, -1.0], 각속도 rad/s [0.001, -0.005, -0.001], 관절 − 서기 최대 1.4°, 명령 [0.1, 0.0, 0.0]

첫 목표 − 서기 자세 (deg): L hip roll -0.2, L hip yaw -0.5, L hip pitch -4.3, L knee pitch +2.7, L ankle pitch +5.5, L ankle roll +1.7, R hip roll +0.8, R hip yaw +0.5, R hip pitch +4.0, R knee pitch -4.1, R ankle pitch -2.4, R ankle roll -1.1


행동 (정책 출력, 배율 전) 184주기. 진동수 = 목표의 주 성분 (0.3–5 Hz), 8 Hz 넘는 비율 = 떨림 지표, Δa/a = 이웃 주기 차이의 표준편차 ÷ 행동 표준편차 (1 Hz 부드러운 움직임 ≈ 0.13, 번갈아 튀면 ≈ 2)

| 관절 | |a| p50 | p99 | 최대 | ±20 잘림 % | 목표−서기 최대° | 주 진동수 Hz | 8 Hz 넘는 비율 | Δa/a |
|---|---|---|---|---|---|---|---|---|
| L hip roll | 0.05 | 0.35 | 0.39 | 0.0 | 5.5 | 0.82 | 0.08 | 0.52 |
| L hip yaw | 0.04 | 0.27 | 0.29 | 0.0 | 4.1 | 1.63 | 0.09 | 0.54 |
| L hip pitch | 0.53 | 1.28 | 1.62 | 0.0 | 23.2 | 0.82 | 0.01 | 0.31 |
| L knee pitch | 0.33 | 2.32 | 2.36 | 0.0 | 33.9 | 0.82 | 0.01 | 0.31 |
| L ankle pitch | 0.36 | 1.16 | 1.18 | 0.0 | 16.9 | 1.90 | 0.04 | 0.50 |
| L ankle roll | 0.12 | 0.50 | 0.54 | 0.0 | 7.8 | 1.63 | 0.01 | 0.26 |
| R hip roll | 0.08 | 0.25 | 0.35 | 0.0 | 5.0 | 0.82 | 0.05 | 0.35 |
| R hip yaw | 0.04 | 0.28 | 0.39 | 0.0 | 5.6 | 0.54 | 0.05 | 0.48 |
| R hip pitch | 0.43 | 1.58 | 1.68 | 0.0 | 24.1 | 1.63 | 0.02 | 0.36 |
| R knee pitch | 0.46 | 2.68 | 2.82 | 0.0 | 40.4 | 1.90 | 0.02 | 0.29 |
| R ankle pitch | 0.45 | 1.27 | 1.34 | 0.0 | 19.2 | 3.53 | 0.12 | 0.52 |
| R ankle roll | 0.17 | 0.61 | 0.64 | 0.0 | 9.2 | 1.63 | 0.01 | 0.24 |


정책 구간 1개 (주파수 분석은 가장 긴 구간 19.1~22.8 s)

| # | 시작 t s | 길이 s | 명령 | 켤 때 앞 숙임° | 앞 숙임 평균° (0.5 s 뒤) | 최대 기울기° | 첫 목표−서기 최대° | 끝 |
|---|---|---|---|---|---|---|---|---|
| 1 | 19.1 | 3.7 | 0.10 0.00 0.00 | -1.2 | 5.6 | 12.0 | 5.5 | 기록 끝 (driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']) |


명령 구간 (속도 측정이 없어 vx는 영상으로 확인; 회전은 자이로 z로 비교 가능, 시뮬 0.8 → 0.85 rad/s)

| t s | 길이 s | 명령 vx vy wz | 자이로 z 평균 rad/s | 기울기 평균° | 최대° | 앞 숙임 평균° | 오른쪽 기울기 평균° |
|---|---|---|---|---|---|---|---|
| 19.1~22.8 | 3.7 | 0.10 0.00 0.00 | -0.039 | 5.8 | 12.0 | 4.4 | 1.4 |

## 6. 드라이버 (GUI가 받은 값)

시각 맞추기: 엔코더 응답 5528개가 npz 값과 정확히 일치 → t_npz = t_gui − 225.682 s (차이 p5–p95 -3~+16 ms)


heartbeat 처음 상태: IDLE (node 1,2,3,4,5,6,7,8,11,12,13,14)

heartbeat 상태 변화

| t s | 상태 | axis_error | 관절 |
|---|---|---|---|
| 0.05 | CLOSED_LOOP_CONTROL | 0 | 12개: R ankle pitch, R ankle roll, L hip yaw, L knee pitch, L hip roll, R hip roll, L hip pitch, R hip pitch, L ankle pitch, R knee pitch, R hip yaw, L ankle roll |
| 22.84 | IDLE | 0 | 6개: L hip yaw, L knee pitch, L hip roll, L hip pitch, L ankle pitch, L ankle roll |


Iq (정책 중 표본; 없으면 기록 전체). 12 N·m 전류 = 학습 토크 한계에 해당하는 전류, '넘음 %' = |Iq 명령|이 그 95 % 이상인 표본. τ(Iq) = 방향 × torque_sign × Iq × kt × 15 를 드라이버 PD 추정 τ와 비교 (기울기 ≈ 1, 상관 ≈ 1이면 PD 모델이 맞음)

| 관절 | node | 표본 Hz | |Iq| p95 A | |Iq| 최대 | |Iq 명령| 최대 | 12 N·m 전류 A | 넘음 % | τ(Iq)/τ(PD) 기울기 | 상관 |
|---|---|---|---|---|---|---|---|---|---|
| L hip roll | 1 | 10 | 2.20 | 2.81 | 2.96 | 11.94 | 0.0 | 0.78 | 0.76 |
| L hip yaw | 3 | 10 | 3.42 | 4.55 | 4.57 | 11.94 | 0.0 | 0.86 | 0.91 |
| L hip pitch | 5 | 10 | 3.69 | 5.01 | 5.37 | 11.94 | 0.0 | 0.34 | 0.25 |
| L knee pitch | 7 | 10 | 8.88 | 12.56 | 12.80 | 11.94 | 5.4 | -1.26 | -0.72 |
| L ankle pitch | 11 | 10 | 5.34 | 5.64 | 5.92 | 9.57 | 0.0 | 1.02 | 0.95 |
| L ankle roll | 13 | 10 | 1.69 | 2.65 | 2.80 | 9.57 | 0.0 | 0.68 | 0.79 |
| R hip roll | 2 | 10 | 3.02 | 3.28 | 3.48 | 11.94 | 0.0 | 0.89 | 0.69 |
| R hip yaw | 4 | 10 | 1.96 | 3.35 | 2.95 | 11.94 | 0.0 | 0.67 | 0.69 |
| R hip pitch | 6 | 10 | 4.52 | 5.73 | 9.95 | 11.94 | 0.0 | 0.05 | 0.06 |
| R knee pitch | 8 | 10 | 7.18 | 7.44 | 9.80 | 11.94 | 0.0 | -0.82 | -0.67 |
| R ankle pitch | 12 | 49 | 4.75 | 7.45 | 7.79 | 9.57 | 0.0 | -0.91 | -0.87 |
| R ankle roll | 14 | 10 | 2.22 | 3.55 | 3.18 | 9.57 | 0.0 | 0.94 | 0.79 |


버스 전압 (Vbus, 2 s마다 node별): 최소 22.30 V, 중앙 22.59 V, 최대 22.78 V, 표본 576개

## 7. 멈추기 직전

마지막 2 s (0.2 s 간격 + 마지막 주기). 멈춘 이유: `driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']`. 안전 정지를 일으킨 주기는 기록되지 않음 (기록 전에 멈춤).

| t s | 단계 | 기울기° | 앞 숙임° | 오른쪽° | 최대 |오차|° | 최대 |τ| N·m | 포화 관절 수 | 작업 ms | 명령 |
|---|---|---|---|---|---|---|---|---|---|
| 20.80 | 정책 | 3.2 | 3.0 | 1.0 | R knee pitch 5 | R knee pitch 3.8 | 0 | 10.1 | 0.10 0.00 0.00 |
| 21.00 | 정책 | 4.6 | 4.5 | 1.1 | R ankle pitch 2 | R ankle pitch 2.5 | 0 | 9.6 | 0.10 0.00 0.00 |
| 21.20 | 정책 | 8.7 | 8.6 | 1.0 | R knee pitch 15 | R ankle pitch 4.7 | 0 | 11.0 | 0.10 0.00 0.00 |
| 21.40 | 정책 | 8.3 | 8.2 | 1.4 | L knee pitch 16 | L ankle pitch 7.6 | 0 | 9.7 | 0.10 0.00 0.00 |
| 21.60 | 정책 | 7.9 | 7.6 | 2.2 | L knee pitch 11 | R ankle pitch 5.7 | 0 | 9.5 | 0.10 0.00 0.00 |
| 21.80 | 정책 | 8.3 | 6.2 | 5.6 | R knee pitch 12 | R knee pitch 15.3 | 1 | 9.5 | 0.10 0.00 0.00 |
| 22.00 | 정책 | 3.7 | 2.1 | 3.0 | R knee pitch 4 | R knee pitch 4.7 | 0 | 9.7 | 0.10 0.00 0.00 |
| 22.20 | 정책 | 3.6 | 1.3 | 3.3 | R knee pitch 3 | R knee pitch 4.5 | 0 | 10.0 | 0.10 0.00 0.00 |
| 22.40 | 정책 | 4.6 | 3.8 | 2.6 | R knee pitch 2 | R knee pitch 3.4 | 0 | 10.1 | 0.10 0.00 0.00 |
| 22.60 | 정책 | 7.4 | 7.2 | 1.4 | L hip pitch 13 | R ankle pitch 7.4 | 0 | 10.1 | 0.10 0.00 0.00 |
| 22.78 | 정책 | 9.8 | 9.6 | 2.0 | R knee pitch 18 | R knee pitch 12.0 | 1 | 11.2 | 0.10 0.00 0.00 |

## 8. 이벤트·GUI 기록

events.txt
```
10:32:11.022 [npz -0.92 s] 시작 요청 (정책 real_clamp12_viblift, 앞으로 0.10 m/s, 영점 이 PC 영점, 토크 한계 12 N·m 켬 (Radxa 목표 자르기, 정책 학습 값), 정지: 기울기 30°·추종 오차 30° 0.5 s·Vbus 21.5 V): L hip roll 부호 -1 영점 0.5236, L hip yaw 부호 -1 영점 0.2441, L hip pitch 부호 -1 영점 3.8354, L knee pitch 부호 -1 영점 -2.3998, L ankle pitch 부호 -1 영점 0.9838, L ankle roll 부호 -1 영점 0.2539, R hip roll 부호 -1 영점 1.0262, R hip yaw 부호 -1 영점 0.3778, R hip pitch 부호 -1 영점 -1.1488,
10:32:11.675 [npz -0.26 s] Radxa에서 시작: 서기 자세로 4 s 이동 (정책 real_clamp12_viblift, 토크 한계 12 N·m, 기울기 정지 30.0°, 추종 오차 정지 30.0° 0.5 s)
10:32:15.975 [npz +4.04 s] 서기 자세 도달, 유지 중 (발이 바닥에 닿으면 '정책 켜기')
10:32:31.038 [npz +19.10 s] 정책 켜기 (발이 바닥에 닿음, IMU 앞 숙임 -1.2° 오른쪽 +1.0°)
10:32:31.149 [npz +19.21 s] 정책 보행 시작
10:32:34.861 [npz +22.92 s] 목표를 자른 주기 52 / 1142, 추종 오차 최대 20.2°, 버스 전압 최저 22.30 V (node 7)
10:32:34.863 [npz +22.92 s] 멈춤: driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']
10:32:35.739 [npz +23.80 s] Radxa 기록 → logs/policy_walk_20261208_103211_real_clamp12_viblift_12Nm/real_walk.npz (879 KB) + real_walk_io.npz
```

gui_log.txt 중 경고·Radxa 줄
```
   225.420 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'started', 'log': '/home/radxa/motor_bridge/logs/real_walk_20261208_103211_real_clamp12_viblift_12Nm.npz', 'policy': 'real_clamp12_viblift', 'turn_policy': None, 'torque_clamp': True, 'limit_nm': 12.0, 'trained_clamp': True, 'tilt_limit_deg': 30.0, 'track_limit_deg': 30.0, 'track_time_s': 0.5}
   248.563 [CAN] [Radxa] stopped: driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']; log -> /home/radxa/motor_bridge/logs/real_walk_20261208_103211_real_clamp12_viblift_12Nm.npz
   248.607 [CAN] [Radxa] [bridge] 정책 보행: {'type': 'stopped', 'reason': "driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']", 'log': '/home/radxa/motor_bridge/logs/real_walk_20261208_103211_real_clamp12_viblift_12Nm.npz', 'log_size': 900658, 'io_log': '/home/radxa/motor_bridge/logs/real_walk_20261208_103211_real_clamp12_viblift_12Nm_io.npz', 'clamp_cycles': 52, 'sent': 1142, 'policy': 'real_clamp12_viblift', 'turn_policy': None, 'track_err_max_deg': 20.2}
   248.607 [GUI] 정책 보행: 멈춤: driver errors ['leg_right_hip_roll_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_yaw_joint 엔코더 응답 5주기 연속 없음', 'leg_right_hip_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_knee_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_pitch_joint 엔코더 응답 5주기 연속 없음', 'leg_right_ankle_roll_joint 엔코더 응답 5주기 연속 없음']
```

## 그림

![overview.png](overview.png)
![joints.png](joints.png)
![torque.png](torque.png)
![last_seconds.png](last_seconds.png)
![spectrum.png](spectrum.png)
