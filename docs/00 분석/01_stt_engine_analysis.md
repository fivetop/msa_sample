# STT 음성인식 엔진 기술 분석

> **분석일**: 2026-04-25  
> **분석 목적**: MSA 회의통합관리시스템의 음성인식(STT) 엔진 선정

---

## 1. 제윤(JEYUN) ↔ ETRI 관계 확인

### 1.1 확인된 사실

| 항목 | 내용 | 근거 |
|------|------|------|
| ETRI 기술지원 | 제윤은 ETRI **'1실 1기업 맞춤형 기술지원 기업'**으로 선정 | [제윤 히스토리](https://www.jeyun.com/homepage/cmsHistory.do) [^1] |
| 공동 R&D | ETRI와 생활밀착형 의료 서비스 플랫폼 공동 연구 | [서울경제 보도](https://sedaily.com) [^2] |
| 음성인식 원천기술 | 자사 보유 주장 (ETRI 기술 기반 커스터마이징 추정) | [제윤 보유기술](https://www.jeyun.com/homepage/cmsSkill.do) [^3] |
| 의회별 튜닝 | 의회별 언어모델 튜닝으로 지역 방언/음색 대응 | [제윤 AI 시스템](https://www.jeyun.com/homepage/cmsNegative.do) [^4] |

### 1.2 제윤 AI 음성인식 핵심 스펙 (공식 사이트 기준)

| 스펙 | 수치/내용 |
|------|----------|
| 인식률 | 99% (지역별 음색, 어눌한 말투 포함) |
| 처리속도 | 1~2초 이내 실시간 |
| 발화자 구분 | 참석자 수 제한 없음 |
| 동시발언 | 정확한 구분 가능 |
| 학습데이터 | 전국 단위 방대한 자체 보유 |
| 언어모델 | 의회별 튜닝 지원 |

> **결론**: 제윤은 ETRI의 음성인식 원천기술을 기반으로 의회 도메인에 특화된 커스터마이징을 수행한 것으로 추정됩니다.

---

## 2. ETRI 기술체험 플랫폼 (e-PreTX) 분석

### 2.1 서비스 개요 (전환 완료)

| 항목 | 내용 |
|------|------|
| 포털 | https://epretx.etri.re.kr/ (구 aiopen.etri.re.kr) |
| 서비스명 | ETRI 기술체험 플랫폼 (e-PreTX) |
| 비용 | **무료** (API Key 발급 필요) |
| 제한 | 1일 최대 1,000건, 건당 최대 20초 |
| 음성 포맷 | 16kHz 샘플링 레이트 |

### 2.2 REST API 명세 (신규)

```
POST http://epretx.etri.re.kr:8000/api/WiseASR_Recognition
Authorization: [발급받은_API_KEY]
Content-Type: application/json; charset=UTF-8
```

**Request Body:**
```json
{
  "request_id": "reserved field",
  "argument": {
    "language_code": "korean",
    "audio": "BASE64_인코딩된_음성데이터"
  }
}
```

**Response:**
```json
{
  "request_id": "reserved field",
  "result": 0,
  "return_type": "com.google.gson.internal.LinkedTreeMap",
  "return_object": {
    "recognized": "인식된 텍스트 결과"
  }
}
```

### 2.3 Java 연동 예시 (신규 e-PreTX 기준)

```java
@Service
public class EtriSttEngine implements SttEngine {
    
    private static final String API_URL = 
        "http://epretx.etri.re.kr:8000/api/WiseASR_Recognition";
    
    @Value("${etri.api.access-key}")
    private String accessKey;
    
    @Override
    public String recognize(byte[] audioData) {
        String base64Audio = Base64.getEncoder().encodeToString(audioData);
        
        Map<String, Object> argument = Map.of(
            "language_code", "korean",
            "audio", base64Audio
        );
        
        Map<String, Object> request = Map.of(
            "request_id", "reserved field",
            "argument", argument
        );
        
        // RestTemplate으로 호출
        RestTemplate restTemplate = new RestTemplate();
        HttpHeaders headers = new HttpHeaders();
        headers.set("Authorization", accessKey); // 헤더에 키 설정
        headers.setContentType(MediaType.APPLICATION_JSON);
        
        HttpEntity<Map> entity = new HttpEntity<>(request, headers);
        ResponseEntity<Map> response = restTemplate.postForEntity(
            API_URL, entity, Map.class
        );
        
        Map<String, Object> returnObject = 
            (Map) response.getBody().get("return_object");
        return (String) returnObject.get("recognized");
    }
}
```

---

## 3. STT 엔진 비교 분석

| 항목 | ETRI 오픈 API | OpenAI Whisper | Google Cloud STT | Naver Clova |
|------|-------------|----------------|-----------------|-------------|
| **비용** | 무료 | 무료 (로컬) | 유료 (60분/월 무료) | 유료 |
| **한국어** | ⭐⭐⭐ 특화 | ⭐⭐ 양호 | ⭐⭐⭐ 우수 | ⭐⭐⭐ 특화 |
| **실시간** | ❌ 파일 기반 | ❌ 파일 기반 | ✅ 스트리밍 | ✅ 스트리밍 |
| **로컬 실행** | ❌ API만 | ✅ 가능 | ❌ API만 | ❌ API만 |
| **일일 제한** | 1,000건 | 없음 | 할당량 제한 | 할당량 제한 |
| **건당 제한** | 20초 | 없음 | 60초 | 60초 |
| **제윤 유사도** | ⭐⭐⭐ 동일 기반 | ⭐ 별개 | ⭐ 별개 | ⭐ 별개 |
| **MSA 학습** | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | ⭐⭐ |

---

## 4. MSA 샘플 적용 방안

### 4.1 아키텍처 설계

```
speech-service/
└── src/main/java/.../
    ├── stt/
    │   ├── SttEngine.java              ← 인터페이스 (추상화)
    │   ├── MockSttEngine.java           ← Phase 1: 시뮬레이션
    │   ├── EtriSttEngine.java           ← Phase 2: ETRI API 연동
    │   └── WhisperSttEngine.java        ← 선택: Whisper 연동
    ├── config/
    │   └── SttConfig.java               ← Profile별 엔진 선택
    └── ...
```

### 4.2 인터페이스 설계

```java
public interface SttEngine {
    /**
     * 음성 데이터를 텍스트로 변환
     * @param audioData 음성 바이너리 (16kHz WAV)
     * @return 인식된 텍스트
     */
    String recognize(byte[] audioData);
    
    /**
     * 엔진 이름 반환
     */
    String getEngineName();
}
```

### 4.3 Profile별 엔진 전환

```yaml
# application.yml
spring:
  profiles:
    active: mock  # mock / etri / whisper

# application-mock.yml → MockSttEngine 활성화
# application-etri.yml → EtriSttEngine 활성화 + API Key 필요
```

### 4.4 단계별 적용 계획

| Phase | 엔진 | 설명 |
|-------|------|------|
| **Phase 1** | MockSttEngine | 미리 준비된 샘플 텍스트 반환 (API Key 불필요) |
| **Phase 2** | EtriSttEngine | ETRI API Key 발급 후 실제 음성인식 연동 |
| **Phase 3** | WhisperSttEngine | 대안 - 로컬 Whisper 서버 연동 (선택) |

---

## 5. 참고 자료 (References)

[^1]: 제윤 히스토리 - https://www.jeyun.com/homepage/cmsHistory.do  
[^2]: 서울경제 보도 (ETRI 공동 R&D) - https://sedaily.com (제윤 ETRI 기술지원 관련)  
[^3]: 제윤 보유기술 - https://www.jeyun.com/homepage/cmsSkill.do  
[^4]: 제윤 AI 음성인식 회의통합관리시스템 - https://www.jeyun.com/homepage/cmsNegative.do  
[^5]: ETRI 오픈 API 포털 - https://aiopen.etri.re.kr/  
[^6]: ETRI 음성인식 API 개발 가이드 - https://aiopen.etri.re.kr/guide/WiseASR  
[^7]: ETRI '1실 1기업 맞춤형 기술지원' 프로그램 - https://www.etri.re.kr (기업지원 페이지)
