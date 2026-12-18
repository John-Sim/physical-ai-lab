# 실험 기록

[실습으로 돌아가기](../labs/01-pickcube/README.md)

## 01 · PickCube-v1

### 2026-12-18 · 노트북 실행 환경 확인

Ubuntu에서 NVIDIA 드라이버가 RTX 4060 Laptop을 인식했습니다. [PyTorch 연산 검사](../labs/01-pickcube/01_check_gpu.py)에서 행렬 곱의 결과 텐서가 `cuda:0`에 생성됐습니다.

| 항목 | 측정값 |
| --- | --- |
| 운영체제 | Ubuntu 22.04.5 LTS (Jammy) |
| GPU | NVIDIA GeForce RTX 4060 Laptop GPU |
| GPU 메모리 | 총 8,188 MiB 중 552 MiB 사용 |
| NVIDIA 드라이버 | 595.99.02 |
| 드라이버가 표시한 CUDA 버전 | 13.2 |
| 시스템 메모리 | 총 30 GiB 중 25 GiB 사용 가능 |
| Conda | 22.9.0 |

측정 명령은 `nvidia-smi`, `lsb_release -a`, `free -h`, `conda --version`입니다. 메모리 사용량은 실습 시작 전 한 시점의 값입니다. 시스템 CUDA Toolkit 설치 버전은 별도로 확인하지 않았습니다.

### 2026-12-18 · PyTorch GPU 연산 확인

저장소 루트에서 `python labs/01-pickcube/01_check_gpu.py`를 실행한 결과입니다.

```text
PyTorch 2.16.0+cu132 CUDA 13.2
CUDA available True
NVIDIA GeForce RTX 4060 Laptop GPU
VRAM (GiB) 7.62
Result torch.Size([1000, 1000]) cuda:0
```

PyTorch가 보고한 GPU 총 메모리는 7.62 GiB입니다. 위 표의 `nvidia-smi` 측정값과 차이가 있어 두 값을 각각 기록했습니다. 이 검사는 GPU 연산 가능 여부를 확인하며, 시뮬레이션 속도나 학습 성능은 측정하지 않습니다.

### 2026-12-18 · PickCube-v1 무작위 제어 10스텝

[02_robot_sim.py](../labs/01-pickcube/02_robot_sim.py)를 실행해 관측과 제어 명령의 구조를 확인했습니다. 단일 환경에서 10개 명령을 순서대로 보냈습니다. 10번째 명령까지 성공과 종료 플래그가 모두 거짓이어서 코드의 반복 횟수 제한으로 멈췄습니다.

| 설정 | 값 |
| --- | --- |
| 명령 | `python labs/01-pickcube/02_robot_sim.py` |
| 시뮬레이션 / 렌더링 | CPU / 비활성화 |
| 환경 / 행동 공간 시드 | 0 / 0 |
| 관측 | `state` · float32 · (1, 42) |
| 행동 | `pd_joint_pos` · float32 · (8,) |

#### 관측 42개와 명령 8개가 다른 이유

팔의 관절 7개와 손가락 관절 2개의 상태를 각각 관측합니다. 명령은 팔 관절 목표각 7개와 두 손가락을 함께 움직이는 정규화된 값 1개입니다. 관측에는 로봇 상태 외에 큐브와 목표에 관한 정보도 들어갑니다.

| 파이썬 슬라이스 | 의미 | 길이 |
| --- | --- | ---: |
| `obs[0, 0:9]` | 팔 관절각 7개와 손가락 변위 2개 | 9 |
| `obs[0, 9:18]` | 관절별 속도 | 9 |
| `obs[0, 18]` | 파지 여부 | 1 |
| `obs[0, 19:26]` | 그리퍼 작업점(TCP)의 위치와 회전 | 7 |
| `obs[0, 26:29]` | 목표 위치 | 3 |
| `obs[0, 29:36]` | 큐브의 위치와 회전 | 7 |
| `obs[0, 36:39]` | 큐브 위치 − TCP 위치 | 3 |
| `obs[0, 39:42]` | 목표 위치 − 큐브 위치 | 3 |

초기 높이는 TCP 182.15 mm, 큐브 중심 20.00 mm, 목표 288.93 mm입니다. 큐브 중심에서 TCP 높이를 빼면 −162.15 mm로 관측 인덱스 38과 일치합니다. 목표와 큐브 중심의 높이 차이도 +268.93 mm로 인덱스 41과 일치합니다.

[PickCube 관측 정의](https://maniskill.readthedocs.io/en/latest/_modules/mani_skill/envs/tasks/tabletop/pick_cube.html) · [Panda 제어기 설정](https://github.com/mani-skill/ManiSkill/blob/main/mani_skill/agents/robots/panda/panda.py)

#### 보상 기록

| 스텝 | 0 | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 보상 | 0.0420 | 0.0206 | 0.0030 | 0.0127 | 0.0197 |
| **스텝** | **5** | **6** | **7** | **8** | **9** |
| 보상 | 0.0071 | 0.0014 | 0.0027 | 0.0040 | 0.0157 |

출력된 보상의 합은 0.1289입니다. 전 구간에서 `success`, `terminated`, `truncated`가 모두 `False`였습니다. 한 에피소드의 일부만 실행했으므로 이 로그로 작업 성공률을 계산하지 않습니다. 다음 실험에서는 경로 계획기로 성공 시범을 수집합니다.

### 검증 현황

- [x] PyTorch 버전과 CUDA 행렬 연산 장치 확인
- [ ] Python 및 ManiSkill 버전 확인
- [x] PickCube 관측과 행동의 크기, 초기화 시드 및 종료 조건
- [ ] 전문가 시범 수, 궤적 길이 및 HDF5 검사 결과

### 합성 데이터 검사

정상 궤적 허용, 마지막 관측 누락 감지, 빈 명령 거부, NaN 감지까지 4개 단위 테스트를 통과했습니다. 이 검사는 로봇 동작이나 학습 성능을 측정하지 않습니다.
