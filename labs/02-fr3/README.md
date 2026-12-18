# Franka Research 3 · PickCube

[프로젝트 홈](../../README.md) · [기존 Panda 실행 기록](../../results/README.md)

**실험 단계** — FR3 로드와 초기 자세 유지를 확인했습니다. 자동 집기 검증은 진행 전입니다. 기존 Panda 관측과 보상은 별도 기록으로 유지합니다.

ManiSkill 3.0.1의 기본 PickCube에 없는 FR3를 로컬 환경으로 등록합니다. Franka Robotics의 [fr3 Xacro](https://github.com/frankarobotics/franka_description/blob/main/robots/fr3/fr3.urdf.xacro)에서 팔의 관성, 메시, 관절 한계를 가져옵니다. 그리퍼, TCP, PD 설정과 동작 계획 절차는 ManiSkill의 두 손가락 예제를 재사용합니다. FR3 전용 제어기 튜닝이나 실기 검증은 하지 않았습니다.

## 1. 모델 생성

Ubuntu에서 기존 ManiSkill 환경을 활성화하고 저장소 루트에서 실행합니다. 외부 모델은 캐시에 두며 커밋하지 않습니다. 이미 내려받은 경우 clone은 생략합니다.

```bash
python -m pip show mani_skill
python -m pip install xacro pyyaml
mkdir -p ~/.cache/physical-ai-lab
FRANKA=~/.cache/physical-ai-lab/franka_description
git clone --depth 1 https://github.com/frankarobotics/franka_description.git "$FRANKA"
git -C "$FRANKA" rev-parse HEAD
python labs/02-fr3/prepare_fr3.py "$FRANKA"
```

생성기는 임시 사본에서 Xacro 패키지 경로를 치환합니다. 모델 버전이 달라 변환이 실패하면 [공식 URDF 생성 절차](https://github.com/frankarobotics/franka_description)를 사용한 뒤 같은 명령 뒤에 `--urdf /path/to/fr3.urdf`를 붙입니다. 기본 fr3 모델의 접두사를 유지해야 합니다. 그리퍼가 포함된 경우에도 공식 모델에서 팔 링크 0~8만 가져옵니다.

## 2. 관절 순서와 초기 상태 확인

```bash
python labs/02-fr3/run_fr3.py
python labs/02-fr3/run_fr3.py --vis
```

출력에서 fr3_joint1~7과 손가락 관절 두 개를 확인합니다. 관측 크기, 명령 범위, TCP 위치를 새로 기록합니다. 첫 명령은 현재 팔 위치를 유지하고 손가락을 엽니다. GUI는 Vulkan이 필요합니다.

### 2026-12-18 · 실행 결과와 뷰어 조작

| 확인 항목 | 실행 결과 |
| --- | --- |
| 활성 관절 | fr3_joint1~7 및 panda_finger_joint1~2 |
| 상태 / 명령 크기 | (1, 42) / (8,) |
| 자세 유지 후 TCP 위치 (m) | (0.000013715, 0.00000020672, 0.16978) |

기존에는 자세 유지 루프가 최대 100스텝을 마치면 창도 닫혔습니다. 수정한 `--vis`는 마지막 자세에서 물리 스텝을 멈추고 화면을 계속 갱신합니다. 마우스로 장면을 살펴본 후 창을 닫거나 터미널에서 Ctrl+C를 누르세요. 자동 종료하려면 `--vis --auto-close`를 사용합니다. 화면을 보는 동안 궤적 표본은 추가되지 않습니다.

## 3. 자동 집기와 데이터 수집

```bash
# Python 3.11, ManiSkill 3.0.1, MPlib 0.1.1
V="$HOME/.cache/physical-ai-lab/fr3-np126"
python -m venv --system-site-packages "$V"
"$V/bin/python" -m pip install --only-binary=:all: --no-deps numpy==1.26.4 opencv-python==4.11.0.86
"$V/bin/python" -m pip check
"$V/bin/python" -X faulthandler -u labs/02-fr3/run_fr3.py --solve --seed 0
```

기존 환경에서 ManiSkill과 MPlib가 설치된 상태로 실행합니다. 보조 환경이 기존 패키지를 공유하므로 NumPy 2 전용 패키지와 충돌할 수 있습니다. 의존성 검사와 화면 없는 실행이 통과하면 같은 터미널에서 아래 명령을 사용합니다.

```bash
"$V/bin/python" labs/02-fr3/run_fr3.py --solve --vis --seed 0 --save datasets/fr3/seed0.h5
```

마지막 스텝에서 성공한 경우에만 새 파일을 만듭니다. 같은 이름의 기존 파일은 덮어쓰지 않습니다. 성공 로그를 확인한 후 검사합니다.

```bash
python labs/01-pickcube/03_inspect.py datasets/fr3/seed0.h5
```

저장 형식은 학습용 최소 HDF5입니다. traj_0 그룹에 상태 T+1개와 명령 T개를 저장합니다. ManiSkill 전체 장면 재생에 필요한 시뮬레이터 상태와 JSON은 포함하지 않습니다.

## 자동 집기 실행 오류 추적

2026-12-18에 `--solve --vis`로 실행했을 때 관측 (1, 42)와 명령 (8,) 출력 후 `Segmentation fault (core dumped)`가 발생했습니다. 최종 성공 판정과 데이터 저장은 확인되지 않았습니다.

### 2026-12-18 · 라이브러리 로딩 확인

같은 Python 프로세스에서 SAPIEN을 먼저 불러온 뒤 MPlib를 불러왔습니다.

```text
SAPIEN OK
MPLIB OK
```

이 순서로 두 모듈을 가져올 때는 충돌이 재현되지 않았습니다. 이 검사에서는 FR3 모델을 플래너에 전달하거나 경로를 계산하지 않았습니다.
### 2026-12-18 · 화면 없이 재현한 충돌

Python 3.11.18, ManiSkill 3.0.1, SAPIEN 3.0.3, MPlib 0.1.1, NumPy 2.4.6, trimesh 5.2.5에서 `--solve`만으로도 충돌했습니다. 마지막 Python 프레임은 `mplib/planner.py` 65행의 `ArticulatedModel` 생성 호출입니다.

별도 Linux 환경의 Python 3.12에서 ManiSkill 기본 Panda URDF와 SRDF를 사용해 MPlib 0.1.1의 같은 생성자를 직접 호출했습니다.

| NumPy | 결과 |
| --- | --- |
| 2.4.6 | SIGSEGV, 종료 코드 139 |
| 1.26.4 | 관절 이름 9개 조회, 종료 코드 0 |

[ManiSkill 이슈 1100](https://github.com/mani-skill/ManiSkill/issues/1100)에서도 유사한 현상이 보고됐습니다. 이 조합에서 발생하는 충돌을 피하려고 NumPy 2와 MPlib 0.1.1을 함께 사용하면 자동 집기 실행 전에 안내 메시지로 중단합니다. 일반 자세 유지에는 이 제한이 없습니다.

### 2026-12-18 · FR3 충돌 메시 경로 수정

Python 3.11.18 보조 환경에서 NumPy 1.26.4를 적용한 뒤 이전 SIGSEGV 대신 메시 로딩 오류가 나타났습니다. SAPIEN용 URDF의 절대 경로 앞에 MPlib 0.1.1이 URDF 폴더를 다시 붙였고, convex 모드는 원본 STL 이름 뒤에 `.convex.stl`을 붙인 파일을 요청했습니다.

[planner_assets.py](planner_assets.py)는 자동 집기 동안 임시 URDF와 SRDF를 사용합니다. 시각 요소는 제외하고 충돌 STL을 상대 경로로 연결합니다. 볼록 껍질 파일이 없으면 trimesh로 생성합니다. 원본 모델과 캐시는 수정하지 않습니다. 볼록 껍질은 오목한 부분을 채울 수 있어 실제 파지 공간과 차이가 날 수 있습니다.

별도 Python 3.12 환경에서 기본 Panda 모델로 경로 중복을 재현했습니다. NumPy 1.26.4, MPlib 0.1.1, trimesh 5.2.5 조합에서 기존 볼록 껍질을 복사한 경우와 새로 생성한 경우 모두 관절 9개를 읽었습니다. FR3 자동 집기 성공 여부는 아직 확인 중입니다.

보조 환경의 OpenCV 5.1은 NumPy 2 이상을 요구하므로 위 설치 예제에 OpenCV 4.11을 지정했습니다. ROS의 nmea-navsat-driver에서 pyserial 누락을 보고하면 보조 환경에만 `"$V/bin/python" -m pip install pyserial==3.5`를 실행할 수 있습니다. 이 경고는 메시 경로 문제와 별개입니다.

 `Final success False`가 출력되면 플래너 초기화는 통과했지만 과제 목표에 도달하지 못했다는 뜻입니다.

### 2026-12-18 · 경로 계획 실패와 고정 조인트 검사

노트북의 보조 환경에서 NumPy 1.26.4, OpenCV 4.11.0.86, pyserial 3.5로 pip check를 통과했습니다. FR3 충돌 메시 9개가 준비됐지만 세 경로 계획이 모두 실패했습니다.

기존 SRDF는 직접 이웃한 링크만 제외했습니다. 손목과 손은 중간에 형상이 없는 플랜지 링크를 두고 고정되어 있어 서로의 상대 위치가 변하지 않습니다. 이제 플래너용 임시 SRDF에서 고정 조인트만 따라 연결된 하나의 조립체 내부에 한해 충돌 검사 제외 쌍을 추가합니다. 원본 URDF와 SRDF는 유지합니다.

| 별도 재현 시험 | 초기 자체 충돌 | 세 목표의 경로 계획 |
| --- | --- | --- |
| Panda 기본 모델과 기존 실습의 인접 링크 규칙 | panda_link7과 panda_hand | 세 번 모두 실패 |
| 동일 모델과 고정 조립체 규칙 | 없음 | 세 번 모두 성공 |

이 시험은 MPlib 0.1.1에서 경로만 계산했습니다. 실제 FR3의 성공 여부는 노트북에서 확인해야 합니다. 기존 실행 명령을 그대로 사용하면 approach, grasp, transfer 단계별로 현재 자세의 충돌 쌍과 목표 좌표가 출력됩니다. 실패하면 이후 동작을 실행하지 않습니다. 빈 충돌 목록은 시작 자세에 대한 결과이며 경로 전체의 성공을 뜻하지 않습니다.

## 검증 범위

파이썬 구문, 합성 팔 링크와 ManiSkill 3.0.1 손 모델 결합, 합성 궤적의 저장과 검사, 실패 시 저장 생략과 덮어쓰기 차단을 확인했습니다. 노트북에서 FR3 로드와 초기 화면 출력을 확인했습니다. 수정 후 창 유지 동작과 경로 계획은 노트북에서 추가 검증이 필요합니다. 플래너용 SRDF에는 고정 조립체 내부의 추가 제외 규칙이 적용됩니다. 모든 예제는 시뮬레이션 전용입니다.
