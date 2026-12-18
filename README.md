# Physical AI Lab

**Robot manipulation in simulation · ManiSkill / PyTorch / HDF5**

## 현재 실습 · Franka Research 3 (FR3)

[FR3 모델 준비 및 실행](labs/02-fr3/README.md) · [로봇 등록과 제어](labs/02-fr3/run_fr3.py) · [성공 궤적 저장](labs/02-fr3/record_demo.py)

Franka 공식 FR3 팔 모델에 ManiSkill의 두 손가락 그리퍼를 연결합니다. 현재는 모델 변환 및 시뮬레이터 실행 검증 단계입니다. 아래 Panda 실험은 초기 환경 점검 기록입니다.

## 초기 실험 · Panda

가상 로봇이 큐브를 집는 한 번의 동작을 관측과 명령으로 분해합니다. 첫 실험의 목표는 학습에 사용할 각 명령이 **그 명령을 보내기 직전의 상태**와 짝을 이루는지 검증하는 것입니다.

[1회차 실습 가이드](labs/01-pickcube/README.md) · [실험 기록](results/README.md) · [데이터 검사 코드](labs/01-pickcube/03_inspect.py)

## PickCube 실험 설계

| 단계 | 확인할 질문 | 산출물 |
| --- | --- | --- |
| 01 · 환경 진단 | PyTorch는 어느 장치에서 계산하는가? | 장치명, 버전, 행렬 연산 결과 |
| 02 · 무작위 제어 | 관절 명령을 보내면 어떤 값이 바뀌는가? | 관측 차원, 보상, 성공 및 종료 플래그 |
| 03 · 시범 수집 | 경로 계획기의 동작을 학습 표본으로 바꿀 수 있는가? | 궤적별 길이와 유효성 검사 결과 |

### 첫 실행

Ubuntu와 Python 3.11을 기준으로 합니다. CPU 환경 한 개와 상태 벡터로 시작합니다. 화면 출력과 CUDA는 첫 제어 실험에 필요하지 않습니다.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python labs/01-pickcube/01_check_gpu.py
python labs/01-pickcube/02_robot_sim.py
```

## 어떤 데이터를 학습에 쓸까?

```mermaid
flowchart TD
    A[PickCube 초기 상태] --> B{명령 생성 방식}
    B --> C[무작위 명령]
    C --> D[관측과 종료 조건 점검]
    B --> E[경로 계획기]
    E --> F[성공 궤적 저장]
    F --> G[길이와 유한값 검사]
    G --> H[행동 복제용 관측과 명령 쌍]
```

무작위 동작은 인터페이스 점검에만 사용합니다. 길이가 T인 전문가 궤적에서 마지막 관측은 최종 상태이므로 학습 입력은 `obs[:-1]`, 정답은 `actions`입니다.

## 검증 범위와 다음 실험

현재 검사 대상은 상태 벡터로 기록한 HDF5 파일입니다. [합성 데이터 테스트](tests/test_inspect.py)는 시뮬레이터 없이 실행할 수 있습니다.

```bash
python -m unittest discover -s tests -v
```

다음 실험에서는 에피소드 단위로 데이터를 분리하고 행동 복제 모델을 학습합니다. 평가용 초기 상태를 고정한 뒤 시범 수에 따른 작업 성공률과 추론 시간을 비교할 계획입니다. RTX 4060 Laptop에서 측정한 결과는 [실험 기록](results/README.md)에 별도로 표시합니다.
