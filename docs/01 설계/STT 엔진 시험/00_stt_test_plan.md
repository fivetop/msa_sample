# STT 엔진 시험 계획서

> **작성일**: 2026-04-25  
> **목적**: MSA 회의통합관리시스템에 적용할 STT 엔진 실증 테스트

---

## 1. 시험 대상 엔진

| 번호 | 엔진 | 방식 | 비용 | 시험 스크립트 |
|------|------|------|------|-------------|
| 01 | ETRI 오픈 API | REST API | 무료 (API Key 필요) | `01_test_etri.py` |
| 02 | OpenAI Whisper | 로컬 실행 | 무료 | `02_test_whisper.py` |
| 03 | Google Cloud STT | REST API | 유료 (60분/월 무료) | _(선택)_ |

---

## 2. 시험 환경

- **OS**: Windows
- **Python**: 3.8.5 (Anaconda)
- **음성 샘플**: `samples/` 폴더 내 WAV 파일 (16kHz)

---

## 3. 시험 절차

### 3.1 ETRI 기술체험 플랫폼 (e-PreTX) 시험

1. https://epretx.etri.re.kr/ 에서 회원가입
2. 마이페이지에서 **Access Key** 확인
3. `01_test_etri.py` 실행:
   ```bash
   python 01_test_etri.py --api-key YOUR_ACCESS_KEY --audio samples/sample_01.wav
   ```

### 3.2 OpenAI Whisper 시험

1. Whisper 설치:
   ```bash
   pip install openai-whisper
   ```
2. `02_test_whisper.py` 실행:
   ```bash
   python 02_test_whisper.py --audio samples/sample_01.wav
   ```

---

## 4. 평가 기준

| 항목 | 설명 | 가중치 |
|------|------|--------|
| 인식 정확도 | 한국어 텍스트 정확도 (%) | 30% |
| 처리 속도 | 응답 시간 (초) | 20% |
| 한국어 특화 | 방언/전문용어 대응 | 20% |
| 통합 용이성 | Java/Spring 연동 난이도 | 15% |
| 비용/제한 | 무료 한도, 건당 제한 등 | 15% |

---

## 5. 시험 결과

> _(시험 실행 후 아래에 기록)_

### 5.1 ETRI 시험 결과
- **상태**: ⬜ 미실시 (API Key 필요)
- 인식 정확도: -
- 처리 속도: -
- 비고: -

### 5.2 Whisper 시험 결과
- **상태**: 🔵 시험 예정
- 인식 정확도: -
- 처리 속도: -
- 비고: -

---

## 6. 파일 구성

```
STT 엔진 시험/
├── 00_stt_test_plan.md          # 이 문서
├── 01_test_etri.py              # ETRI API 테스트 스크립트
├── 02_test_whisper.py           # Whisper 테스트 스크립트
├── 03_generate_sample.py        # TTS로 테스트 음성 생성 (완료)
└── samples/                     # 테스트 음성 파일 (3개 생성됨)
    ├── sample_01.wav            # 회의 개의 선언
    ├── sample_02.wav            # 건의안 발의
    └── sample_03.wav            # 투표 안내
```
