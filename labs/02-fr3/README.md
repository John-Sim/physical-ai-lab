# Franka Research 3 · PickCube

[프로젝트 홈](../../README.md) · [기존 Panda 실행 기록](../../results/README.md)

**실험 단계** — FR3 모델 로드 및 집기 검증 대기. 기존 Panda 관측과 보상은 별도 기록으로 유지합니다.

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

## 3. 자동 집기와 데이터 수집

```bash
python -m pip install mplib
python labs/02-fr3/run_fr3.py --solve --vis --seed 0 --save datasets/fr3/seed0.h5
```

마지막 스텝에서 성공한 경우에만 새 파일을 만듭니다. 같은 이름의 기존 파일은 덮어쓰지 않습니다. 성공 로그를 확인한 후 검사합니다.

```bash
python labs/01-pickcube/03_inspect.py datasets/fr3/seed0.h5
```

저장 형식은 학습용 최소 HDF5입니다. traj_0 그룹에 상태 T+1개와 명령 T개를 저장합니다. ManiSkill 전체 장면 재생에 필요한 시뮬레이터 상태와 JSON은 포함하지 않습니다.

## 검증 범위

파이썬 구문, 합성 팔 링크와 ManiSkill 3.0.1 손 모델 결합, 합성 궤적의 저장과 검사, 실패 시 저장 생략과 덮어쓰기 차단을 확인했습니다. 실제 FR3 Xacro 변환, SAPIEN 로드, GUI와 경로 계획은 별도 실행이 필요합니다. SRDF는 인접 링크만 제외합니다. 모든 예제는 시뮬레이션 전용입니다.
