# 실험 기록

[실습으로 돌아가기](../labs/01-pickcube/README.md)

## 01 · PickCube-v1

### 2026-12-18 · 노트북 실행 환경 확인

Ubuntu에서 NVIDIA 드라이버가 RTX 4060 Laptop을 인식했습니다. 다음 단계는 [PyTorch 연산 검사](../labs/01-pickcube/01_check_gpu.py)로 실제 텐서 연산 장치를 확인하는 것입니다.

| 항목 | 측정값 |
| --- | --- |
| 운영체제 | Ubuntu 22.04.5 LTS (Jammy) |
| GPU | NVIDIA GeForce RTX 4060 Laptop GPU |
| GPU 메모리 | 총 8,188 MiB 중 552 MiB 사용 |
| NVIDIA 드라이버 | 595.99.02 |
| 드라이버가 표시한 CUDA 버전 | 13.2 |
| 시스템 메모리 | 총 30 GiB 중 25 GiB 사용 가능 |
| Conda | 22.9.0 |

측정 명령은 `nvidia-smi`, `lsb_release -a`, `free -h`, `conda --version`입니다. 메모리 사용량은 실습 시작 전 한 시점의 값입니다. CUDA Toolkit 설치 버전과 PyTorch의 CUDA 사용 여부는 아직 확인하지 않았습니다.

### 다음 검증 항목

- [ ] Python, PyTorch, ManiSkill 버전 및 행렬 연산 장치
- [ ] PickCube 관측과 행동의 크기, 초기화 시드 및 종료 조건
- [ ] 전문가 시범 수, 궤적 길이 및 HDF5 검사 결과

### 합성 데이터 검사

정상 궤적 허용, 마지막 관측 누락 감지, 빈 명령 거부, NaN 감지까지 4개 단위 테스트를 통과했습니다. 이 검사는 로봇 동작이나 학습 성능을 측정하지 않습니다.
