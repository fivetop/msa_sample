# 회의통합관리시스템 MSA 설계서

> **프로젝트명**: msa_sample (회의통합관리시스템)  
> **참조**: 제윤(JEYUN) AI 음성인식 회의통합관리시스템  
> **기술 스택**: Java 17+ / Spring Boot 3.x / Spring Cloud  
> **작성일**: 2026-04-25  
> **상태**: 🔵 설계 검토 중

---

## 1. 시스템 개요

### 1.1 목적
지방의회/국회 등에서 진행되는 회의의 전 과정을 관리하는 시스템.  
회의 등록 → 진행(음성인식) → 발언 기록 → 투표/표결 → 회의록 생성 → 공개까지의 워크플로우를 MSA로 구현합니다.

### 1.2 전체 업무 흐름 (Business Workflow)

```mermaid
graph TD
    %% 1단계: 준비 단계 (A)
    A1[의사일정 등록] --> A_Gate[A: 회의 준비 완료]
    A2[안건/의안 등록] --> A_Gate
    A3[참석자 확인] --> A_Gate
    A4[회의자료 배포] --> A_Gate

    %% 2단계: 진행 단계 (B)
    A_Gate --> B1[전자시나리오 운영]
    A_Gate --> B2[발언 관리/음성인식]
    A_Gate --> B3[전자투표/표결]
    A_Gate --> B4[메신저/발언제어]

    B1 & B2 & B3 & B4 --> B_Gate[B: 회의 진행 종료]

    %% 3단계: 작성 단계 (C)
    B_Gate --> C1[AI 텍스트 자동변환]
    B_Gate --> C2[초안 자동생성]
    B_Gate --> C3[편집/교정]
    B_Gate --> C4[검토/확정]

    C1 & C2 & C3 & C4 --> C_Gate[C: 회의록 확정]

    %% 4단계: 공개 단계 (D)
    C_Gate --> D1[홈페이지 업로드]
    C_Gate --> D2[영상회의록 연계]
    C_Gate --> D3[검색 서비스 제공]

    D1 & D2 & D3 --> Finish([D: 최종 서비스 완료])

    %% 스타일 정의
    style A_Gate fill:#dbeafe,stroke:#3b82f6,stroke-width:2px
    style B_Gate fill:#fff4dd,stroke:#d4a017,stroke-width:2px
    style C_Gate fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    style Finish fill:#e1f5fe,stroke:#01579b,stroke-width:3px
```

### 1.3 MSA란?
```
┌───────────────────────────┐        ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐
│   모놀리식 (한 덩어리)      │        │회의  │ │발언  │ │투표  │ │회의록│
│ 회의+발언+투표+회의록 전부  │  →     │서비스│ │서비스│ │서비스│ │서비스│
│                           │        └──────┘ └──────┘ └──────┘ └──────┘
└───────────────────────────┘         각각 독립 배포/확장 가능
```

| 항목 | 모놀리식 | MSA |
|------|---------|-----|
| 배포 | 전체를 한번에 | 서비스별 독립 배포 |
| 확장 | 전체 복제 | 필요한 서비스만 확장 |
| 장애 | 하나 죽으면 전체 죽음 | 나머지는 동작 |
| 기술 | 하나의 스택 | 서비스별 다른 기술 가능 |

### 1.3 핵심 패턴

| 패턴 | 역할 | 이 프로젝트에서 |
|------|------|----------------|
| **API Gateway** | 클라이언트 단일 진입점 | Spring Cloud Gateway |
| **Service Discovery** | 서비스 위치 자동 탐색 | Netflix Eureka |
| **서비스 간 통신** | 서비스끼리 데이터 교환 | OpenFeign (동기) |
| **DB per Service** | 서비스별 독립 DB | H2 (인메모리) |

---

## 2. 전체 아키텍처

### 2.1 시스템 구성도

```mermaid
graph TB
    Client[🖥️ Client]
    Client -->|HTTP| GW[🚪 API Gateway :8080]
    
    GW -->|/api/meetings/**| MS[🏛️ Meeting Service :8081]
    GW -->|/api/speeches/**| SS[🎤 Speech Service :8082]
    GW -->|/api/votes/**| VS[🗳️ Vote Service :8083]
    GW -->|/api/minutes/**| MNS[📝 Minutes Service :8084]
    GW -->|/api/members/**| MBS[👤 Member Service :8085]
    
    MS & SS & VS & MNS & MBS -->|등록| EUR[📡 Eureka :8761]
    GW -->|등록| EUR
    
    MNS -->|Feign| MS
    MNS -->|Feign| SS
    MNS -->|Feign| VS
    SS -->|Feign| MS
    SS -->|Feign| MBS
    VS -->|Feign| MS
    
    MS --- DB1[(Meeting DB)]
    SS --- DB2[(Speech DB)]
    VS --- DB3[(Vote DB)]
    MNS --- DB4[(Minutes DB)]
    MBS --- DB5[(Member DB)]
    
    style GW fill:#4CAF50,color:#fff
    style EUR fill:#FF9800,color:#fff
    style MS fill:#2196F3,color:#fff
    style SS fill:#9C27B0,color:#fff
    style VS fill:#E91E63,color:#fff
    style MNS fill:#009688,color:#fff
    style MBS fill:#795548,color:#fff
```

### 2.2 요청 흐름 예시 (회의록 생성)

```mermaid
sequenceDiagram
    participant C as Client
    participant GW as Gateway
    participant MNS as Minutes Service
    participant MS as Meeting Service
    participant SS as Speech Service
    participant VS as Vote Service
    
    C->>GW: POST /api/minutes (meetingId)
    GW->>MNS: 라우팅
    MNS->>MS: GET /api/meetings/{id} (회의 정보)
    MS-->>MNS: 회의 정보
    MNS->>SS: GET /api/speeches/meeting/{id} (발언 목록)
    SS-->>MNS: 발언 목록
    MNS->>VS: GET /api/votes/meeting/{id} (투표 결과)
    VS-->>MNS: 투표 결과
    MNS->>MNS: 회의록 자동 생성
    MNS-->>GW: 201 Created
    GW-->>C: 회의록 반환
```


### 2.3 상세 로직 흐름도 (Detailed Logic Flow)

```mermaid
graph TD
    Start([회의 시작]) --> Prep[의사일정 및 참석자 확인]
    Prep --> Audio[음성 입력 수집]
    
    Audio --> IsVoice{음성 감지?}
    IsVoice -- No --> Wait[대기 및 노이즈 제거]
    Wait --> IsVoice
    
    IsVoice -- Yes --> STT[STT 엔진 호출: ETRI/Whisper]
    STT --> Conf{인식 신뢰도 > 80%?}
    
    Conf -- No --> Flag[수동 교정 플래그 표시]
    Conf -- Yes --> Save[발언 데이터 저장: Speech DB]
    
    Flag --> Save
    Save --> MeetingEnd{회의 종료?}
    
    MeetingEnd -- No --> Audio
    MeetingEnd -- Yes --> Aggregate[서비스 간 데이터 통합: Feign]
    
    Aggregate --> GenMinutes[회의록 초안 자동 생성]
    GenMinutes --> Review{관리자 검토?}
    
    Review -- 수정필요 --> Edit[회의록 수정/편집]
    Edit --> Review
    
    Review -- 확정 --> Publish([회의록 공개 및 배포])
    
    style IsVoice fill:#fff4dd,stroke:#d4a017
    style Conf fill:#fff4dd,stroke:#d4a017
    style MeetingEnd fill:#fff4dd,stroke:#d4a017
    style Review fill:#fff4dd,stroke:#d4a017
    style Start fill:#e1f5fe,stroke:#01579b
    style Publish fill:#e1f5fe,stroke:#01579b
```

---

## 3. 프로젝트 구조

```
msa_sample/
├── docs/                             # 설계 문서
├── docker-compose.yml
├── settings.gradle
├── build.gradle
├── README.md
│
├── discovery-server/                 # Eureka (서비스 디스커버리)
├── api-gateway/                      # Gateway (라우팅)
│
├── member-service/                   # 의원/참석자 관리
│   └── src/main/java/.../
│       ├── controller/MemberController.java
│       ├── service/MemberService.java
│       ├── repository/MemberRepository.java
│       ├── entity/Member.java
│       └── dto/MemberDto.java
│
├── meeting-service/                  # 회의 관리
│   └── src/main/java/.../
│       ├── controller/MeetingController.java
│       ├── service/MeetingService.java
│       ├── repository/MeetingRepository.java
│       ├── entity/{Meeting, Agenda}.java
│       ├── dto/MeetingDto.java
│       └── client/MemberClient.java
│
├── speech-service/                   # 발언 관리 (음성인식 연계)
│   └── src/main/java/.../
│       ├── controller/SpeechController.java
│       ├── service/SpeechService.java
│       ├── repository/SpeechRepository.java
│       ├── entity/Speech.java
│       ├── dto/SpeechDto.java
│       ├── client/{MeetingClient, MemberClient}.java
│       ├── stt/                          # ★ STT 엔진 (추상화)
│       │   ├── SttEngine.java            # 인터페이스
│       │   ├── MockSttEngine.java         # Phase 1: 시뮬레이션
│       │   └── EtriSttEngine.java         # Phase 2: ETRI API 연동
│       └── config/SttConfig.java          # Profile별 엔진 선택
│
├── vote-service/                     # 전자투표/표결
│   └── src/main/java/.../
│       ├── controller/VoteController.java
│       ├── service/VoteService.java
│       ├── repository/{VoteRepository, VoteRecordRepository}.java
│       ├── entity/{Vote, VoteRecord}.java
│       └── client/MeetingClient.java
│
└── minutes-service/                  # 회의록 관리
    └── src/main/java/.../
        ├── controller/MinutesController.java
        ├── service/MinutesService.java
        ├── repository/MinutesRepository.java
        ├── entity/Minutes.java
        └── client/{MeetingClient, SpeechClient, VoteClient}.java
```

---

## 4. 서비스 상세 설계

### 4.1 인프라 서비스

| 서비스 | 포트 | 역할 |
|--------|------|------|
| **Discovery Server** | 8761 | Eureka - 서비스 등록/탐색 |
| **API Gateway** | 8080 | 라우팅, 단일 진입점 |

**Gateway 라우팅 규칙:**

| 경로 | 대상 |
|------|------|
| `/api/members/**` | member-service |
| `/api/meetings/**` | meeting-service |
| `/api/speeches/**` | speech-service |
| `/api/votes/**` | vote-service |
| `/api/minutes/**` | minutes-service |

---

### 4.2 Member Service (의원/참석자 서비스) - 포트 8085

**Entity: Member**

| 필드 | 타입 | 설명 |
|------|------|------|
| id | Long (PK) | 의원 ID |
| name | String | 이름 |
| party | String | 소속 정당 |
| district | String | 지역구 |
| position | String | 직위 (의장, 부의장, 위원 등) |
| status | String | 상태 (ACTIVE, INACTIVE) |
| createdAt | LocalDateTime | 등록일 |

**API:**

| Method | URL | 설명 |
|--------|-----|------|
| POST | `/api/members` | 의원 등록 |
| GET | `/api/members` | 전체 조회 |
| GET | `/api/members/{id}` | 단건 조회 |
| PUT | `/api/members/{id}` | 수정 |
| DELETE | `/api/members/{id}` | 삭제 |

---

### 4.3 Meeting Service (회의 서비스) - 포트 8081

**Entity: Meeting**

| 필드 | 타입 | 설명 |
|------|------|------|
| id | Long (PK) | 회의 ID |
| title | String | 회의명 (예: 제320회 본회의) |
| generation | Integer | 대수 (예: 9) ★ 화면분석 반영 |
| meetingType | String | 정례회(REGULAR) / 임시회(TEMPORARY) |
| committeeType | String | 본회의/상임위원회/특별위원회 ★ 화면분석 반영 |
| sessionNumber | Integer | 회기 번호 (예: 295) |
| sequence | Integer | 차수 (예: 1 = 제1차) ★ 화면분석 반영 |
| meetingDate | LocalDate | 회의일 |
| startTime | LocalTime | 시작 시간 |
| endTime | LocalTime | 종료 시간 |
| location | String | 회의장소 |
| chairmanId | Long | 의장(사회자) ID |
| status | String | SCHEDULED → IN_PROGRESS → ADJOURNED → CLOSED |
| createdAt | LocalDateTime | 등록일 |

**Entity: Agenda (안건)**

| 필드 | 타입 | 설명 |
|------|------|------|
| id | Long (PK) | 안건 ID |
| meetingId | Long (FK) | 회의 ID |
| orderNumber | Integer | 안건 순서 |
| title | String | 안건명 |
| description | String | 안건 설명 |
| proposer | String | 제안자 (예: 김OO 의원) ★ 화면분석 반영 |
| proposerCount | Integer | 발의 의원 수 ★ 화면분석 반영 |
| result | String | 처리 결과 (PENDING, PASSED, REJECTED, DEFERRED) |

**API:**

| Method | URL | 설명 |
|--------|-----|------|
| POST | `/api/meetings` | 회의 등록 |
| GET | `/api/meetings` | 전체 조회 (필터: 날짜, 유형, 상태) |
| GET | `/api/meetings/{id}` | 단건 조회 |
| PUT | `/api/meetings/{id}` | 수정 |
| PUT | `/api/meetings/{id}/status` | 상태 변경 |
| POST | `/api/meetings/{id}/agendas` | 안건 추가 |
| GET | `/api/meetings/{id}/agendas` | 안건 목록 조회 |

---

### 4.4 Speech Service (발언 서비스) - 포트 8082

**Entity: Speech**

| 필드 | 타입 | 설명 |
|------|------|------|
| id | Long (PK) | 발언 ID |
| meetingId | Long | 회의 ID |
| memberId | Long | 발언자 ID |
| agendaId | Long (nullable) | 관련 안건 ID |
| speechOrder | Integer | 발언 순서 |
| content | String (TEXT) | 발언 내용 (음성→텍스트) |
| startTime | LocalTime | 발언 시작 시간 |
| endTime | LocalTime | 발언 종료 시간 |
| speechType | String | 발언 유형 (질의, 답변, 토론, 보고 등) |
| createdAt | LocalDateTime | 등록일 |

**API:**

| Method | URL | 설명 |
|--------|-----|------|
| POST | `/api/speeches` | 발언 등록 |
| GET | `/api/speeches/meeting/{meetingId}` | 회의별 발언 조회 |
| GET | `/api/speeches/{id}` | 단건 조회 |
| PUT | `/api/speeches/{id}` | 발언 내용 수정 |
| DELETE | `/api/speeches/{id}` | 삭제 |
| GET | `/api/speeches/member/{memberId}` | 의원별 발언 조회 |
| POST | `/api/speeches/recognize` | ★ 음성→텍스트 변환 (STT) |

**STT 엔진 구조** (상세: `docs/00 분석/01_stt_engine_analysis.md` 참조):

```java
// 인터페이스로 추상화 → Profile에 따라 엔진 교체 가능
public interface SttEngine {
    String recognize(byte[] audioData);  // 음성 → 텍스트
    String getEngineName();
}

// Phase 1: MockSttEngine (샘플 텍스트 반환)
// Phase 2: EtriSttEngine (ETRI 오픈 API 연동)
//   - Endpoint: http://aiopen.etri.re.kr:8000/WiseASR/Recognition
//   - 무료, 1일 1,000건, 건당 20초
//   - 근거: 제윤이 ETRI '1실1기업 맞춤형 기술지원' 기업으로 선정된 이력
```

---

### 4.5 Vote Service (투표/표결 서비스) - 포트 8083

**Entity: Vote (표결 건)**

| 필드 | 타입 | 설명 |
|------|------|------|
| id | Long (PK) | 투표 ID |
| meetingId | Long | 회의 ID |
| agendaId | Long | 안건 ID |
| title | String | 표결 제목 |
| voteType | String | NAMED(기명) / ANONYMOUS(무기명) |
| status | String | READY → OPEN → CLOSED |
| totalCount | Integer | 전체 인원 |
| agreeCount | Integer | 찬성 |
| disagreeCount | Integer | 반대 |
| abstainCount | Integer | 기권 |
| result | String | PASSED / REJECTED |
| createdAt | LocalDateTime | 생성일 |

**Entity: VoteRecord (개별 투표 기록 - 기명투표 시)**

| 필드 | 타입 | 설명 |
|------|------|------|
| id | Long (PK) | 기록 ID |
| voteId | Long (FK) | 투표 ID |
| memberId | Long | 의원 ID |
| choice | String | AGREE / DISAGREE / ABSTAIN |

**API:**

| Method | URL | 설명 |
|--------|-----|------|
| POST | `/api/votes` | 표결 생성 |
| GET | `/api/votes/meeting/{meetingId}` | 회의별 표결 조회 |
| GET | `/api/votes/{id}` | 표결 상세 (결과 포함) |
| PUT | `/api/votes/{id}/open` | 투표 시작 |
| PUT | `/api/votes/{id}/close` | 투표 종료 & 집계 |
| POST | `/api/votes/{id}/records` | 투표하기 |
| GET | `/api/votes/{id}/records` | 투표 기록 조회 |

---

### 4.6 Minutes Service (회의록 서비스) - 포트 8084

**Entity: Minutes**

| 필드 | 타입 | 설명 |
|------|------|------|
| id | Long (PK) | 회의록 ID |
| meetingId | Long | 회의 ID |
| title | String | 회의록 제목 |
| content | String (TEXT) | 회의록 본문 (발언+표결 통합) |
| status | String | DRAFT → REVIEW → CONFIRMED → PUBLISHED |
| createdBy | String | 작성자 |
| confirmedAt | LocalDateTime | 확정일 |
| publishedAt | LocalDateTime | 공개일 |
| createdAt | LocalDateTime | 생성일 |

**API:**

| Method | URL | 설명 |
|--------|-----|------|
| POST | `/api/minutes/generate/{meetingId}` | 회의록 자동 생성 (핵심!) |
| GET | `/api/minutes` | 전체 조회 |
| GET | `/api/minutes/{id}` | 단건 조회 |
| PUT | `/api/minutes/{id}` | 내용 수정 |
| PUT | `/api/minutes/{id}/status` | 상태 변경 (검토→확정→공개) |
| GET | `/api/minutes/meeting/{meetingId}` | 회의별 회의록 조회 |

**회의록 자동 생성 로직 (MSA 핵심 포인트!):**

```
1. meetingId로 Meeting Service 호출 → 회의 정보 + 안건 목록 조회
2. meetingId로 Speech Service 호출 → 발언 목록 시간순 조회
3. meetingId로 Vote Service 호출 → 표결 결과 조회
4. 위 데이터를 조합하여 회의록 초안 자동 생성
5. status = "DRAFT"로 저장
```

---

## 5. 기술 스택

| 카테고리 | 기술 | 용도 |
|---------|------|------|
| Language | Java 17 | 기본 언어 |
| Framework | Spring Boot 3.2.x | 서비스 기반 |
| Cloud | Spring Cloud 2023.0.x | MSA 패턴 |
| Gateway | Spring Cloud Gateway | API Gateway |
| Discovery | Netflix Eureka | 서비스 등록/발견 |
| Communication | OpenFeign | 서비스 간 HTTP 호출 |
| **STT** | **ETRI 오픈 API** | **음성인식 (Phase 2)** |
| DB | H2 Database | 인메모리 DB |
| ORM | Spring Data JPA | DB 접근 |
| Build | Gradle 8.x | 빌드 도구 |
| Container | Docker + Compose | 컨테이너화 |

---

## 6. 실행 방법

```bash
# 순서대로 실행 (Eureka 먼저!)
cd discovery-server && ./gradlew bootRun   # 1. Eureka
cd member-service && ./gradlew bootRun     # 2. 의원
cd meeting-service && ./gradlew bootRun    # 3. 회의
cd speech-service && ./gradlew bootRun     # 4. 발언
cd vote-service && ./gradlew bootRun       # 5. 투표
cd minutes-service && ./gradlew bootRun    # 6. 회의록
cd api-gateway && ./gradlew bootRun        # 7. Gateway

# 또는 Docker Compose
docker-compose up --build
```

---

## 7. 포트 정리

| 서비스 | 포트 | URL |
|--------|------|-----|
| Eureka Dashboard | 8761 | http://localhost:8761 |
| API Gateway | 8080 | http://localhost:8080 |
| Meeting Service | 8081 | http://localhost:8081/api/meetings |
| Speech Service | 8082 | http://localhost:8082/api/speeches |
| Vote Service | 8083 | http://localhost:8083/api/votes |
| Minutes Service | 8084 | http://localhost:8084/api/minutes |
| Member Service | 8085 | http://localhost:8085/api/members |

---

## 8. 구현 계획

### Phase 1: 기본 MSA 구조 (현재 목표)
- [x] 설계서 작성
- [x] 사이트 분석 (제윤, 대전의회, 광주북구의회)
- [x] STT 엔진 분석 (ETRI)
- [ ] Gradle 멀티모듈 프로젝트 세팅
- [ ] Discovery Server (Eureka)
- [ ] API Gateway
- [ ] Member Service (CRUD)
- [ ] Meeting Service (CRUD + 안건) - 화면분석 반영 필드 포함
- [ ] Speech Service (CRUD + Feign + MockSttEngine)
- [ ] Vote Service (CRUD + 표결 로직)
- [ ] Minutes Service (자동 생성 + Feign)
- [ ] 테스트 데이터 (data.sql)
- [ ] Docker Compose
- [ ] README.md

### Phase 2: STT 연동 + 고급 패턴
- [ ] **ETRI 오픈 API 연동 (EtriSttEngine)**
- [ ] Circuit Breaker (Resilience4j)
- [ ] Config Server (설정 중앙화)
- [ ] Distributed Tracing (Zipkin)
- [ ] 비동기 이벤트 (RabbitMQ)

### Phase 3: 프로덕션 (선택)
- [ ] Spring Security + JWT
- [ ] 실제 DB (PostgreSQL)
- [ ] Kubernetes 배포
- [ ] 모니터링 (Prometheus + Grafana)

---

> **💡 학습 포인트**
> 1. 도메인별 서비스 분리 (회의, 발언, 투표, 회의록)
> 2. Service Discovery로 서비스 위치 자동 탐색
> 3. API Gateway로 단일 진입점 제공
> 4. OpenFeign으로 서비스 간 통신 (회의록 생성 시 3개 서비스 호출)
> 5. 서비스별 독립 DB 운영
> 6. **외부 API 연동 패턴** (STT 엔진 추상화 + ETRI API)

---

## 관련 분석 문서

| 번호 | 문서명 | 경로 |
|------|--------|------|
| 1 | 제윤 사이트 분석서 | `docs/00 분석/00_site_analysis_jeyun.md` |
| 2 | STT 엔진 기술 분석 | `docs/00 분석/01_stt_engine_analysis.md` |
