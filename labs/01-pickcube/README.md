# 01 · Franka Panda로 큐브 집기

2026-12-18 · [프로젝트 개요](../../README.md) · [실험 기록](../../results/README.md)

모든 명령은 저장소 최상위 폴더에서 실행합니다. 가상 로봇 전용 예제이며 실제 구동기에 무작위 명령을 전달하지 않습니다.

## 1. 장치 확인

[설치 절차](../../README.md)를 마치고 `01_check_gpu.py`의 결과를 확인합니다. CPU가 표시돼도 다음 단계로 진행할 수 있습니다. GPU 사용이 필요하면 NVIDIA 드라이버 상태와 [PyTorch 설치 옵션](https://pytorch.org/get-started/locally/)을 확인합니다.

## 2. 한 스텝 읽기

[02_robot_sim.py](02_robot_sim.py)는 초기화와 무작위 행동의 시드를 0으로 설정합니다. 환경 하나에서 최대 10회 실행하며 종료 조건이 충족되면 멈춥니다.

| 반환값 | 해석 |
| --- | --- |
| obs | 로봇과 물체의 관측값. 첫 축은 병렬 환경 수 |
| action | 현재 관측을 바탕으로 보낼 명령. 여기서는 무작위 표본 |
| reward | 해당 스텝의 과제 점수 |
| info의 success | 환경이 판정한 과제 성공 여부 |
| terminated / truncated | 과제 종료와 시간 제한 등 외부 조건에 따른 중단 |

ROS 2의 관절 상태와 명령 토픽을 짝지을 때처럼 시간 순서를 유지합니다. 시각 t의 행동을 실행해 반환받은 관측은 t+1의 상태입니다.

## 3. 경로 계획기로 성공 시범 수집

Linux 환경에서 [ManiSkill 공식 예제](https://maniskill.readthedocs.io/en/latest/user_guide/demos/scripts.html)를 사용합니다. 설치 버전에 따라 옵션이 달라질 수 있어 먼저 도움말을 확인합니다.

```bash
python -m pip install mplib
python -m mani_skill.examples.motionplanning.panda.run -h
python -m mani_skill.examples.motionplanning.panda.run \
  -e PickCube-v1 -o state -n 1 --only-count-success \
  --sim-backend cpu --record-dir ./datasets
python labs/01-pickcube/03_inspect.py datasets
```

시각화가 필요하면 수집 명령에 `--vis`를 추가합니다. 화면 출력에는 그래픽 환경이 필요합니다. 실패가 반복되면 Ctrl+C로 중단하고 로그를 확인합니다. 성공한 시범만 기록하므로 저장 개수로 성공률을 계산할 수 없습니다.

## 4. 검사 결과 해석

검사기는 폴더 아래 모든 HDF5 파일의 traj_ 그룹을 읽습니다. 단일 파일 경로도 지정할 수 있습니다. 각 그룹에서 2차원 상태 및 명령 배열, 비어 있지 않은 명령, T+1개 관측, 유한한 수치를 확인합니다. 영상이나 딕셔너리 관측은 검사 범위에서 제외합니다.

검사를 통과해도 과제 성공을 보증하지 않습니다. 수집 로그와 JSON 메타데이터에서 제어 모드와 성공 여부를 별도로 확인합니다.
