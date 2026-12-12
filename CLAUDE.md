# ASMR_ActuatorTest 작업 메모 (Claude Code 세션용)

- 결과 보고와 중간 진행 메모는 모두 **한국어**로 한다.
- 팀원용 문서는 노션에 있다. 루트 README.md는 노션 링크만 둔다.

## Radxa (로봇 온보드 컴퓨터) 접속

| 항목 | 값 (2026-11-12 확인) |
|---|---|
| 보드 | Radxa ROCK3 Model C (ROCK 3C), aarch64, 4코어, RAM 1.9 GB, 저장공간 59 GB |
| OS | Debian 12 (bookworm), 커널 6.1.84-10-rk2410-nocsf, Python 3.11.2 |
| 호스트 이름 | `rock-3c` → 노트북에서 `rock-3c.local`(mDNS)로 찾아짐 |
| 계정 | 사용자 `radxa`. 이 노트북에서는 SSH 키로 비밀번호 없이 접속됨. 비밀번호는 저장소 루트의 `radxa.local.env`에 있음 (git에 안 올라가는 파일) |
| 호스트 키 | ed25519 `SHA256:rJpJZSgPHMewFTAYWLRMeWG6x0xYA1CkbkcEvsRYIwc` (다르면 다른 기기) |

공개 저장소이므로 비밀번호는 이 파일에 쓰지 않는다. `radxa.local.env`에만 둔다.

### 연결 구성

**Wi-Fi (2026-12-10부터 기본)**

- Radxa `wlan0`가 연구실 Wi-Fi `SRBL313_327`(2.4 GHz)에 스스로 붙는다. 팀원이 설정했다.
  - NetworkManager에 저장된 Wi-Fi 프로필은 SRBL313_327(우선순위 20), RISE_2.4G, RISE 5G, RISE_5G, 301-916-5G.
  - 같은 때 시간대도 Asia/Seoul(KST)로 바뀌어 있었다.
- 12-10 주소: Radxa 192.168.0.14 (공유기 192.168.0.1의 DHCP라 바뀔 수 있음), 노트북 Wi-Fi 192.168.0.9.
- Radxa는 이 Wi-Fi로 인터넷과 NTP를 쓴다 (12-10 ping 8.8.8.8 OK, 시계 동기화됨). 노트북 ICS가 필요 없다.
- 노트북에서는 `ssh radxa-wifi`로 접속한다 (아래 '노트북 쪽 설정'). GUI 설정 `config/robot_config.json`의 `radxa_host`도 `radxa-wifi`로 바꿨다.
- 12-10 측정: ping 60번 손실 0 (평균 12 ms, 최대 40 ms), GUI–중계 왕복 16–17 ms. 랜선은 1.2 ms였다.

**랜선 (2026-11-12 ~ 12-09)**

- 노트북 유선랜(Windows 어댑터 이름 `이더넷`)과 Radxa(`end1`)를 랜선으로 직접 연결했다.
- 12-10에 보니 `Wired connection 1`에 주소 10.76.170.2/24가 더해져 있었고, 게이트웨이는 비어 있었다. 팀원 노트북(10.76.170.9)이 랜선으로 접속한 기록이 있다 (12-08 오후, 12-10 오전). 192.168.137.188은 그대로라 우리 랜선 접속도 된다.
- 노트북에서 **인터넷 연결 공유(ICS)** 를 켜 두었다 (Wi-Fi를 이더넷으로 공유).
  - 노트북: 192.168.137.1
  - Radxa: **고정 IP 192.168.137.188/24** (게이트웨이·DNS 192.168.137.1). 2026-11-20에 NetworkManager 프로필 `Wired connection 1`을 manual로 바꿨다. 노트북 ICS의 DHCP가 응답하지 않아 Radxa가 주소를 못 받았기 때문이다.
  - 다른 네트워크(학교 공유기 등)에 꽂으려면 DHCP로 되돌린다: `sudo nmcli con mod "Wired connection 1" ipv4.method auto ipv4.addresses "" ipv4.gateway "" ipv4.dns "" && sudo nmcli con up "Wired connection 1"`
- Radxa는 노트북을 거쳐 인터넷과 DNS를 쓴다. 2026-11-20에 한때 Wi-Fi가 "공유됨"으로 표시되는데도 ICS의 NAT·DNS·DHCP가 모두 응답하지 않았다. 사용자가 공유를 껐다 켜니 다시 됐다 (ping 8.8.8.8, DNS, HTTPS, NTP 동기화 확인). 노트북을 재부팅한 뒤 Radxa 인터넷이 안 되면 같은 방법을 쓴다 (아래 '연결이 안 될 때' 2). 고정 IP라 이때도 Radxa 접속 자체는 된다.

### 접속 (PowerShell, Git Bash 둘 다)

이 노트북에는 SSH 키 인증이 설정되어 있다 (2026-11-12). 비밀번호를 묻지 않는다.

```powershell
ssh radxa-wifi                     # Wi-Fi로 대화형 접속 (rock-3c.local을 mDNS로 찾음)
ssh radxa                          # 랜선으로 대화형 접속 (별칭: radxa, rock-3c, rock-3c.local → 192.168.137.188)
ssh radxa "uname -a; ip -br addr"  # 명령 하나 실행하고 끝
```

아래 예의 `radxa`는 Wi-Fi일 때 `radxa-wifi`로 바꿔 쓴다.

파일 복사 예:

```powershell
scp -r "$env:USERPROFILE\Desktop\ASMR_ActuatorTest\MotorTestGUI" radxa:~/
scp radxa:/etc/os-release .
```

노트북 쪽 설정:
- 전용 키: `~\.ssh\id_ed25519_radxa`. 암호 없음. 지문은 `SHA256:Jc6Uudnb3lv5dwLEP8S9lDSQEbEmutz9UqNkMFT7pto`이고, Radxa `~/.ssh/authorized_keys`에 등록되어 있다.
- `~\.ssh\config`에 `Host radxa rock-3c rock-3c.local` 항목이 있다 (HostName **192.168.137.188**, User radxa, IdentitiesOnly yes). 처음 추가하기 전 파일은 `config.bak_before_radxa`, HostName을 rock-3c.local에서 고정 IP로 바꾸기 전 파일은 `config.bak_before_static_ip`로 백업했다 (2026-11-20, mDNS 이름 찾기가 자주 실패해서).
- 2026-12-10: 같은 파일에 `Host radxa-wifi`를 더했다 (HostName rock-3c.local, **HostKeyAlias rock-3c.local**, 같은 키). 더하기 전 파일은 `config.bak_before_radxa_wifi`. HostKeyAlias 덕분에 Wi-Fi 주소가 바뀌어도 기존 Radxa 호스트 키로 확인한다.
- `~\.ssh\known_hosts`에 `rock-3c.local`과 `192.168.137.188`의 호스트 키가 들어 있다.
- 다른 PC에서는 그 PC의 키를 따로 등록해야 한다.

### Claude 세션에서 명령을 실행할 때

- `ssh -o BatchMode=yes -o ConnectTimeout=8 radxa "명령"`을 쓴다. BatchMode 덕분에 비밀번호 창에서 멈추지 않는다. 명령마다 새로 접속해도 된다.
- Wi-Fi일 때 Git Bash의 ssh는 `.local` 이름을 못 찾는다. 그래서 `radxa-wifi` 대신 주소를 직접 준다: `ssh -o BatchMode=yes -o ConnectTimeout=8 -o HostName=192.168.0.14 -o HostKeyAlias=rock-3c.local radxa "명령"`. 주소는 PowerShell `Resolve-DnsName rock-3c.local`로 확인한다. PowerShell(Windows ssh)에서는 `ssh radxa-wifi`가 그대로 된다. GUI도 Windows ssh를 쓴다.
- 실험 중에는 Radxa에 접속하거나 파일을 복사하지 않는다. GUI의 중계가 돌고 있고, 접속할 때마다 GUI처럼 파일을 덮어쓰게 되기 때문이다.
- radxa 계정은 `adm`·`systemd-journal` 그룹이 아니라서 `journalctl`로는 자기 기록만 보인다. `journalctl --list-boots`(재부팅 시각)는 보인다.
- 길거나 여러 줄인 작업은 `ssh radxa 'bash -s' < 스크립트파일`로 보낸다.
- Windows에 들어 있는 `ssh-keyscan`(OpenSSH_for_Windows 9.5)은 Radxa의 키 교환 방식(sntrup761)을 몰라서 실패한다. 호스트 키를 다시 받아야 하면 Git Bash의 `ssh-keyscan`(OpenSSH 10.2)을 쓴다. `ssh`/`scp`는 Windows 것도 문제없다.
- 키 인증이 안 될 때만 paramiko + 비밀번호로 접속한다.
  - paramiko는 세션 scratchpad에 별도 venv를 만들어 설치한다. `odrv051` 가상환경에는 설치하지 않는다.
  - 접속 정보는 `radxa.local.env`에서 읽는다.
  - 한 연결에서 `exec_command`는 한 번만 쓴다. 두 번째 채널을 열면 연결이 끊겼다 (2026-11-12에 두 번 재현). 여러 명령은 `bash -s`로 한 번에 보낸다.
- Radxa에서 패키지 설치, 네트워크·시스템 설정 변경, 재부팅은 **사용자에게 먼저 묻는다**. 상태를 읽는 명령만 바로 실행해도 된다.
- Radxa `~/.ssh/authorized_keys`에는 이 노트북 키 말고도 2026-11-11에 등록된 키가 하나 더 있다. 지우지 않는다.

### 연결이 안 될 때

**Wi-Fi일 때**

- 노트북이 `SRBL313_327`에 붙어 있는지 본다.
- PowerShell에서 `Resolve-DnsName rock-3c.local`로 Radxa 주소(192.168.0.x)가 나오는지 본다. 안 나오면 Radxa 전원을 확인한다. 공유기 관리 화면의 접속 목록에서 `rock-3c`를 찾아볼 수도 있다.
- 주소가 나오는데 `ssh radxa-wifi hostname`이 안 되면 `ssh -o HostName=<주소> radxa-wifi hostname`으로 시험한다.
- 그래도 안 되면 랜선을 꽂고 아래 순서로 한다 (GUI 주소 칸은 `radxa`).

**랜선일 때**

1. 노트북 이더넷 주소를 확인한다.

   ```powershell
   Get-NetIPAddress -InterfaceAlias "이더넷" -AddressFamily IPv4
   ```

   192.168.137.1이 아니라 169.254.x.x라면 공유가 이더넷에 적용되지 않은 것이다. 2026-11-12에 처음 설정했을 때도 그랬고, 다시 적용해서 해결했다.
2. 공유를 다시 적용한다 (노트북 설정 변경이라 사용자가 직접 한다).
   1. `Win + R`을 누르고 `ncpa.cpl` 입력 → Enter.
   2. **Wi-Fi**를 오른쪽 클릭 → **속성** → **공유** 탭.
   3. "다른 네트워크 사용자가 이 컴퓨터의 인터넷 연결을 통해 연결할 수 있도록 허용"의 체크를 풀고 **확인**.
   4. 같은 곳에서 다시 체크하고, "홈 네트워킹 연결"에서 **이더넷**을 고른 뒤 **확인**.
   5. 랜선을 뺐다 꽂거나 Radxa를 재부팅한다.
3. Radxa 주소를 찾는다. `Resolve-DnsName rock-3c.local`을 실행하거나, 192.168.137.2~254로 ping을 돌린다. Radxa 유선 MAC은 `9E-35-EF-B1-FC-E1`이다.
4. 공유 없이 랜선만 꽂으면 DHCP가 없어서 Radxa가 IPv6 링크 로컬 주소(`fe80::5507:7849:6547:982`)로 잠깐씩만 보인다. 2026-11-20부터는 고정 IP라 DHCP와 상관없이 192.168.137.188로 보여야 한다.
5. IPv4가 안 될 때의 비상 접속: IPv6 링크 로컬로 접속된다 (Radxa가 보이는 순간에만). `ssh -i ~/.ssh/id_ed25519_radxa -o IdentitiesOnly=yes -o HostKeyAlias=rock-3c.local radxa@fe80::5507:7849:6547:982%12` (12 = 노트북 '이더넷' ifIndex, `(Get-NetAdapter -Name "이더넷").ifIndex`로 확인).

### 처음 상태 (2026-11-12, 옛 기록)

- CAN 인터페이스 없음. USB 장치도 없음 (CANable은 노트북에 꽂혀 있음).
- python-can 설치 안 됨.
- 시간은 NTP로 맞춰져 있고, 시간대는 UTC.
- 12-10 기준으로는 CANable 두 개와 BMI088이 Radxa에 붙어 있고, 시간대는 KST이며, Wi-Fi로 NTP를 맞춘다 (위 '연결 구성').

### MotorTestGUI의 Radxa 경유 모드 (2026-11-20 추가)

- GUI 위쪽 **Radxa 경유**를 켜고 연결하면, GUI가 `MotorTestGUI/radxa/can_bridge.py`를 Radxa `~/motor_bridge/`에 복사(`ssh radxa "cat > ..."`)하고 `ssh -L`로 실행한다. 중계는 Radxa의 `/tmp/motortestgui_*.sock` 유닉스 소켓에서만 받는다 (포트를 열지 않음).
- 중계는 표준 라이브러리만 쓴다 (설치 없음). CANable은 `/dev/ttyACM*` 중 USB 16d0:117e를 자동으로 찾아 slcan으로 연다. `--socketcan can0`도 지원.
- 안전: GUI에서 0.5 s 동안 아무것도 안 오거나, 연결·SSH가 끊기면 본 적 있는 모든 node에 IDLE을 보낸다.
- 2026-11-20: radxa 계정을 `dialout` 그룹에 넣었다 (`/dev/ttyACM*` 접근용, 사용자 허락받음). 고정 IP로 바꾼 뒤 실제 Radxa에서 SSH 경로를 시험했다 (CAN 장치 없이 `--allow-empty`): 복사 0.4 s, 왕복 1.2 ms, 끊으면 중계 프로그램과 소켓 정리됨. 같은 날 CANable 두 개를 Radxa에 꽂고 실기 확인: `/dev/ttyACM0` = 일련번호 …6C4845 (오른다리, 노트북에서는 COM17), `/dev/ttyACM1` = …884845 (왼다리, COM16). Radxa 경유로 12개 heartbeat 10 Hz 누락 없음, GUI 방식 폴링 50 Hz, 엔코더 요청→응답 평균 4.7 ms (직결 약 0.5 ms), 버스 점유 15%씩, 송신 실패 0.
- 2026-12-10: `/dev/ttyACM0`/`1` 순서가 바뀌어 있었다 (ACM0 = …884845 왼다리, ACM1 = …6C4845 오른다리). GUI와 중계는 노드가 어느 버스에서 들어오는지로 다리를 알아내므로 순서는 상관없다.
- ⚠ Radxa 전원이 꺼지면 중계도 꺼져 IDLE을 못 보낸다. 드라이버 `enable_watchdog`도 false라서, 모터 전원이 살아 있으면 모터가 마지막 목표를 붙잡고 있을 수 있다. 12-08 정책 보행 중 '연결 끊김' 두 번(103911, 104333)이 이 경우였다. 12-10에 `journalctl --list-boots`로 확인했다: 그 시각에 Radxa가 정상 종료 없이 꺼졌다 다시 켜졌고, npz도 남지 않았다. 사용자가 그때 비상정지를 눌렀는지, Radxa 전원이 빠진 것인지는 아직 모른다.

### IMU (2026-11-23)

- 로봇의 IMU는 **BMI088** (Grove 6-Axis)이다. 헤더 핀 1 (3.3 V), 3 (I2C3 SDA), 5 (I2C3 SCL), 6 (GND)에 꽂혀 있다. `/dev/i2c-3`에서 가속도 0x19, 자이로 0x69.
- 사용자 허락을 받고 바꾼 것: 오버레이 `rk3568-i2c3-m0` 켬 (`sudo rsetup enable_overlays rk3568-i2c3-m0.dtbo` + 재부팅), smbus2 0.6.1을 radxa 계정 `~/.local`에 설치 (인터넷이 없어 노트북에서 받은 wheel로). numpy 1.24.2는 원래 있었고 radxa는 원래 i2c 그룹이었다. i2c-tools(i2cdetect)는 없다.
- sudo는 비밀번호가 필요하다. `radxa.local.env`의 값을 화면에 내지 않고 stdin으로 넘긴다: `grep '^RADXA_PASSWORD=' radxa.local.env | cut -d= -f2- | tr -d '\r\n' | ssh radxa 'sudo -S -p "" 명령'`.
- I2C3는 기본 100 kHz라 `imu_reader.py`의 BMI088 필터가 약 300 Hz로 돈다. MotorTestGUI의 IMU 사용법은 `MotorTestGUI/README.md` 11절.
- 같은 날 Radxa 인터넷이 안 됐다 (노트북 ICS). 시계도 NTP를 못 맞춰 3일 늦었다 (Nov 20으로 표시).

### 정책 보행 (2026-11-24)

- 사용자 허락을 받고 onnxruntime 1.22.1(+ coloredlogs, flatbuffers, humanfriendly, mpmath, packaging, protobuf, sympy)을 radxa 계정 `~/.local`에 설치했다. 인터넷이 없어 노트북에서 `pip download --platform manylinux_2_27_aarch64 --python-version 311 --only-binary=:all:`로 받은 wheel을 scp로 보내 `pip install --user --break-system-packages --no-index --find-links`로 넣었다. PyYAML 6.0은 원래 있었다.
- 정책 점검: `ssh radxa "cd ~/motor_bridge && python3 walk_policy.py"` → ok, 기준 차이 4.3e-6, 한 스텝 0.81 ms.
- 정책은 Radxa의 CAN 중계 안에서 돈다 (`MotorTestGUI/README.md` 12절). GUI 정책 보행 탭에서 시작·정지.
- 2026-11-25: RL 세션이 `real_clamp12` / `real_clamp9` / `real_clamp6`을 학습했다 (RL 레포 5be5fd2). Radxa 목표 자르기를 학습에 넣었고, 한계는 각 `policy.yaml`의 `torque_clamp_nm` 값이다.
  - 파일은 `MotorTestGUI/radxa/policies/`에 두었다. GUI 탭 맨 위 드롭다운에서 고르고, 연결할 때 Radxa에 복사된다.
  - 안전 기준도 RL 절차서대로 바꿨다: 기울기 정지 30°, 추종 오차 30°·0.5 s(자른 목표 기준), Vbus 21.5 V 미만이면 GUI가 멈춤, 정책 켜기 직전 IMU 앞 숙임 2°.
  - 노트북에서 정책 4개를 점검했고 PC 통합 시험 32/32를 통과했다. 같은 날 현장에서 Radxa 점검도 ALL OK (한 스텝 0.72–0.77 ms).
- 2026-11-30: RL 세션이 제자리 회전 정책 `real_clamp12_turn`과 정책 전환(`SwitchingWalkPolicy`)을 올렸다 (RL 레포 487d7f7, DEPLOY.md 15절). 서기·보행은 `real_clamp12`, 회전만 하는 명령이면 `real_clamp12_turn`.
  - GUI에 **서기·회전** 탭을 만들었다: 보행(W)·서기(S)·왼쪽 회전(A)·오른쪽 회전(D) 버튼. 사용법은 `MotorTestGUI/README.md` 13절.
  - `radxa/real_walk.py`는 487d7f7 그대로다. `real_walk_loop.py`는 487d7f7에 우리 것 두 가지(`stand_requested`, `policy_created`)를 더했다.
  - PC 시험 29/29 (11-25 시험 32/32, 12/12도 다시 통과). Radxa에 새 파일을 복사하고 `python3 walk_policy.py`로 점검했다: 다섯 정책 OK, `switch rule: OK`. 실물로는 아직 돌리지 않았다.
- 2026-12-08: RL 세션이 `real_clamp12_viblift`를 올렸다 (RL 레포 b5bf303, DEPLOY.md 16절: 자이로 진동 내성 + 발 높이, 걷기·서기만 검증). '정책 보행' 탭 드롭다운 맨 위에 넣었다 (기본 선택은 그대로 `real_clamp12`). 노트북 점검 차이 4.9e-6, PC 시험 10/10. Radxa 점검은 아직 (Radxa가 연결돼 있지 않았음). 다음 시험 전에 영점(GUI vs 팀 스토퍼, 최대 4.1° 차이)을 하나로 정해야 한다.
  - 같은 날 Radxa에 새 파일을 복사하고 점검: 여섯 정책 ALL OK (viblift 차이 4.9e-6, 0.74 ms), switch rule OK.
  - GUI '영점·방향 설정' 탭 맨 위에 **영점 세트**를 넣었다: '이 PC 영점'(robot_config.json) ↔ '가동범위 기반 팀 영점'(팀 레포 legs/calibration.json을 `config/team_zero.json`으로 가져옴, '팀 레포에서 가져오기'). 12-09부터는 팀 영점 하나만 쓴다 (아래). 사용법은 `MotorTestGUI/README.md` 5절.
  - 같은 날 사용자가 계산 방식을 바꾼 팀 calibration.json을 줘서 '가동범위 기반 팀 영점'을 그 값으로 바꿨다 (`config/team_zero.json`, file_date 2026-12-08). 이 PC 영점과 최대 3.75° (왼쪽 hip pitch) 차이. 팀 레포에서 다시 가져오면 12-07 판으로 덮이니 주의.
- 2026-12-09: RL 세션이 멈춤·서기·제자리 회전 정책 `real_clamp12_stopturn`(5차 model_21994)과 새 전환 규칙을 올렸다 (RL 레포 2844e29, DEPLOY.md 17절). 걷기는 `real_clamp12_viblift`. stopturn의 policy.yaml `switch_stand_policy: turn` → 선속도 명령이면 걷기, 명령 0·회전만이면 바로 stopturn, 정책 켜기도 stopturn.
  - 사용자 요청으로 GUI에 **수동조작** 탭을 만들었다: 방향키를 누르고 있는 동안 ↑ 전진 · ← 왼쪽 회전 · → 오른쪽 회전, 모두 떼면 서기 (명령 0). 탭이 보이고 GUI 창이 앞에 있을 때만 키를 받고, 탭·창이 바뀌면 뗀 것으로 본다. 사용법은 `MotorTestGUI/README.md` 14절.
  - `radxa/real_walk.py`는 2844e29 그대로로 바꿨다 (`real_clamp12_turn`에는 키가 없어 서기·회전 탭은 옛 규칙 그대로). 중계 VERSION 2026-12-09.
  - 같은 날 사용자 결정: 영점은 **가동범위 기반 팀 영점 하나**. 드롭다운에서 '이 PC 영점'을 뺐다. 팀 파일이 있으면 늘 팀 영점이고, 없으면 예전 PC 영점으로 읽되 정책 탭은 시작하지 않는다 (README 5절).
- 2026-12-10: Radxa가 Wi-Fi로만 붙어 있어서 `radxa-wifi` 별칭을 만들고 GUI 기본 주소를 그것으로 바꿨다 (위 '연결 구성').
  - GUI와 같은 묶음으로 새 파일을 복사했다. 해시는 노트북과 같았다.
  - `python3 walk_policy.py` 결과: 일곱 정책 ALL OK, stopturn 차이 4.8e-6·0.80 ms, 두 전환 규칙 OK (viblift + stopturn → `stand policy turn`).
  - IMU를 읽어 확인했다. 중계 판은 2026-12-09이고, CANable 2개와 IMU가 잡혔다.
  - 같은 날 Wi-Fi로 수동조작 탭 첫 실물 실험을 시작했다 (결과는 기록을 받은 뒤 정리).
