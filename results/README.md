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

### 검증 현황

- [x] PyTorch 버전과 CUDA 행렬 연산 장치 확인
- [ ] Python 및 ManiSkill 버전 확인
- [ ] PickCube 관측과 행동의 크기, 초기화 시드 및 종료 조건
- [ ] 전문가 시범 수, 궤적 길이 및 HDF5 검사 결과

### 합성 데이터 검사

정상 궤적 허용, 마지막 관측 누락 감지, 빈 명령 거부, NaN 감지까지 4개 단위 테스트를 통과했습니다. 이 검사는 로봇 동작이나 학습 성능을 측정하지 않습니다.
