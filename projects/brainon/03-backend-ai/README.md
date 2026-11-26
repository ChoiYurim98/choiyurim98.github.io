[← BrainOn Overview](../README.md) · [Portfolio Home](../../../README.md) · [Original Team Repository](https://github.com/brainCDSS/BrainCDSS/tree/dev)

## 03. Backend & AI Service Integration

Django/DRF 기반 임상 데이터·의료영상 AI 분석·AI Assistant·의약품 안전성 검사·알림 서비스 연계 및 도메인별 API·비즈니스 로직 구성

인증·권한 및 데이터 관계 검증을 통한 임상 Workflow 일관성 관리

| Integration | Core Implementation |
| :--- | :--- |
| **Clinical Backend** | Imaging/DICOM · Surgical Planning · JWT/RBAC · 임상 데이터 관계 및 업무 상태 검증 |
| **AI Assistant & MCP** | Django Gateway · Assistant Service · MCP Clinical Tools · Vertex AI Gemini · Context/Scope/Trace |
| **Medical AI Inference** | 영상·모델 입력 검증 · Celery 비동기 추론 요청 · FastAPI · GCS Artifact · 분석 상태 및 결과 연계 |
| **Medication Safety** | 식약처 DUR OpenAPI · Local DB 동기화 · 약품/성분 Mapping · Medication Safety · CDS Hooks |

### 03.1 Clinical Backend Engineering — 임상 API 및 비즈니스 로직

환자·진료(Encounter)·영상검사·AI 분석·처방 간 데이터 관계 연계 및 도메인별 API의 업무 상태·접근권한 검증 구조 구성

#### Backend Application Structure

Imaging·Surgical Planning의 API 계층별 책임 및 조회·업무 처리 경로

```mermaid
flowchart LR
    C["React / Flutter"] --> V["DRF View / API"]
    V -.-> P["Permission / Access Check"]
    V -.-> S["Serializer / Validation & Response"]
    V -->|"조회"| Q["Selector"]
    V -->|"업무 처리"| B["Service"]
    Q --> M["Django Model / ORM"]
    B --> M
    M <--> D[("PostgreSQL")]
    B -.-> A["AuditLog"]
```

| Layer | Responsibility |
| :--- | :--- |
| **View / API** | HTTP 요청·응답 처리 및 도메인별 API 진입점 구성 |
| **Permission** | 인증 사용자 및 역할별 API 접근 조건 검증 |
| **Serializer** | 입력 데이터 검증 및 응답 구조 구성 |
| **Selector** | 도메인 데이터 조회 로직 구성 |
| **Service** | 비즈니스 로직, 참조 관계·업무 상태 검증 및 데이터 변경 |
| **Model / ORM** | PostgreSQL 데이터 모델과 관계 및 영속 상태 관리 |

<details open>
<summary><strong>Imaging / DICOM — 영상검사 API</strong></summary>

- 영상검사 처방(Imaging Order), Study, History, Viewer Session API 구현
- 환자·진료·영상검사 정보의 관계 검증 및 영상 조회 흐름과 Backend API 연계
- Serializer·Permission·Selector·Service 계층 기반 조회·변경 로직 및 데이터 검증 분리
- Frontend 담당자와 영상검사 및 Viewer Session의 API 요청·응답 계약 조율

| Implementation | Clinical Workflow |
| :--- | :--- |
| **Imaging Order** | 환자·진료와 연결된 영상검사 처방 처리 |
| **Study / History** | 영상검사 정보 및 검사 이력 조회 |
| **Viewer Session** | 의료영상 조회 화면과 Backend 세션 정보 연계 |

**Code:** [Imaging API](https://github.com/brainCDSS/BrainCDSS/tree/dev/backend/apps/imaging/api)

</details>

<details open>
<summary><strong>Surgical Planning — 수술계획 API</strong></summary>

- 수술계획 생성·조회·수정, Clip 생성·변경·삭제, 협업 메시지 기능 구현
- Patient·Encounter·Imaging Study·AI Analysis 간 참조 관계 검증
- 역할별 접근 조건, 확정·취소 상태의 수정 제한, Version 기반 동시 수정 제어 적용
- 주요 변경사항의 Audit 기록과 실제 구현 API 우선 Routing 구성

```mermaid
flowchart TD
    R["수술계획 API 요청"] --> P["권한 및 입력 검증"]
    P --> V["환자 · 진료 · 영상 · AI 분석 관계 검증"]
    V --> S["업무 상태 및 Version 검증"]
    S --> T["계획 / Clip / 협업 메시지 처리"]
    T --> D[("PostgreSQL")]
    T -.-> A["Audit 기록"]
```

**Code:** [Surgical Planning Service](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/surgical_planning/services/planning.py) · [Imaging / Surgical Planning Commit](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2)

</details>

<details>
<summary><strong>Authentication, Authorization & API Routing</strong></summary>

- JWT/RBAC 인증·권한 공동 구현 및 도메인별 Permission 연계
- 인증 사용자의 역할과 요청 대상 데이터에 대한 접근 조건 검증
- `config/urls.py`의 실제 구현 API 우선 Routing 구성 (Generated/Fallback API 대비)
- 병렬 개발 과정의 Surgical Planning 관련 Permission·Serializer·View·Service 변경사항 비교 및 통합

**Evidence:** [PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) · [06. 트러블슈팅](../06-troubleshooting/README.md)

</details>

> 데이터 정합성·Transaction·Row Lock·Version의 세부 설계: [04. 데이터 정합성 및 비동기 처리](../04-data-async/README.md)

---

### 03.2 AI Assistant & MCP Integration — 임상정보 조회 및 AI 응답

Django Assistant Gateway·Assistant Service·MCP Server·Vertex AI Gemini 연계

인증된 사용자 Context 기반 질문 유형별 Tool Routing 및 임상정보 조회 범위 구성으로 일반 질문·환자별 조회·전체 업무 현황 조회 지원

| Component | Implementation |
| :--- | :--- |
| **Django Assistant Gateway** | 사용자 인증, Actor·Role·Patient Scope 구성 및 요청 전달 |
| **Assistant Service** | 질문 유형 판단, 규칙 기반 Tool Routing 및 Gemini 응답 연계 |
| **MCP Server / Tool Registry** | 허용된 Tool 선택, 입력 조건 및 접근 범위 검증 |
| **Django Internal API** | 인증된 조회 전용 임상정보 API 제공 |
| **Vertex AI Gemini** | 질문 및 조회된 Context를 활용한 AI 응답 생성 |

#### Assistant Request Flow

```mermaid
sequenceDiagram
    participant U as React / Flutter
    participant B as Django Gateway
    participant A as Assistant Service
    participant M as MCP Server
    participant D as Django Internal API
    participant G as Vertex AI Gemini
    U->>B: Assistant Request
    B->>B: Authentication / Actor / Role / Scope
    B->>A: Message / Context / Trace ID
    alt 일반 질문
        A->>G: Message
    else 임상정보 또는 업무 현황 조회
        A->>M: Selected Tool Call
        M->>M: Allowlist / Scope Validation
        M->>D: Authenticated Read-only Request
        D-->>M: Clinical Context
        M-->>A: Tool Result
        A->>G: Message + Retrieved Context
    end
    G-->>A: Generated Response
    A-->>B: Assistant Result
    B-->>U: Response
```

#### Context-aware Tool Routing

| Request Type | Tool / Context | Access Condition |
| :--- | :--- | :--- |
| **General Question** | 일반 지식 질문 및 Gemini 응답 | 인증된 사용자 요청 |
| **Patient Tools** | 환자 요약, 예약, 현재 복용약, 약물안전성 결과, 최근 검사, 영상 AI 결과, 의무기록 요약 | `patient_id` 및 `patient_scope` 검증 |
| **Global Tools** | 오늘 예약 현황, 응급환자 Worklist, 미회신 협진 Worklist | Tool별 Role 검증 |

- Django에서 인증 사용자를 기준으로 Actor·Role·`patient_scope` 구성
- 환자 미선택 일반 질문 처리 및 질문 유형에 따른 MCP Tool 선택 호출
- Patient Tool과 Global Tool의 입력 조건 및 권한 검사 분리
- MCP Registry와 Django Internal API 간 조회 전용 임상정보 접근 경계 구성
- `request_id`·`trace_id` 기반 Backend·Assistant·MCP 간 요청 추적 경로 연계

<details>
<summary><strong>Implementation Evidence — Assistant / MCP</strong></summary>

- [Django Assistant Gateway](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/assistant/api/chat.py)
- [Django Internal MCP API](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/assistant/api/internal_mcp.py)
- [Assistant Chat Flow](https://github.com/brainCDSS/BrainCDSS/blob/dev/assistant-service/src/flows/chat.ts)
- [MCP Client](https://github.com/brainCDSS/BrainCDSS/blob/dev/assistant-service/src/mcp-client/client.ts)
- [MCP Tool Registry](https://github.com/brainCDSS/BrainCDSS/blob/dev/mcp-server/src/tools/registry.py)
- [Assistant / MCP Implementation Commit](https://github.com/brainCDSS/BrainCDSS/commit/a5460a939bcd73243b0a35377b2ba46ecff86ee9)
- [ADR-004 · MCP through Backend API](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/decisions/ADR-004-mcp-through-backend-api.md)

</details>

---

### 03.3 Medical AI Inference — 비동기 추론 및 결과 연계

Django Backend의 의료영상 AI 분석 요청 검증 및 RabbitMQ/Celery 기반 FastAPI 추론 서비스 연계

PostgreSQL 기반 임상 데이터 흐름에 분석 상태·결과 반영 및 GCS Artifact·Web/Mobile 알림 통합

```mermaid
flowchart TD
    U["의료진 분석 요청"] --> B["Django Inference API"]
    B --> V["영상 상태 · 입력 Artifact · 모델 검증"]
    V --> D[("분석 요청 / 상태 DB")]
    V --> MQ["RabbitMQ"]
    MQ --> W["Celery Inference Worker"]
    W -->|"추론 요청"| I["FastAPI Inference Service"]
    I <--> G[("GCS / AI Artifacts")]
    I -->|"추론 결과"| S["Worker: 결과 검증 · 상태 갱신"]
    W -.-> FERR["재시도 · 최종 실패 처리"]
    FERR --> D
    S --> D
    S -.-> A["알림 연계"]
    A --> F["FCM Web / Mobile"]
```

| Processing Stage | Implementation |
| :--- | :--- |
| **Request Validation** | 영상검사 상태, 허용된 NIfTI Artifact·Series, 모델 및 설정 정보 검증 |
| **Async Dispatch** | RabbitMQ/Celery를 통해 HTTP 요청과 추론 작업 실행 분리 |
| **Inference Integration** | FastAPI 기반 추론 서비스의 요청·결과 계약 및 Cloud Run 연계 |
| **Result Integration** | 분석 결과와 GCS Artifact를 임상정보에 연결하고 PostgreSQL에 분석 상태·결과 반영 |
| **Failure Handling** | 작업 시도 이력, 재시도 가능한 오류, 최종 실패 상태 및 Failure Code 관리 |
| **Notification Integration** | FCM Web/Mobile 알림 변경사항 통합 및 분석 처리 흐름 연계 |

`QUEUED` · `PROCESSING` · `RETRYING` · `COMPLETED` · `FAILED` 기반 분석 상태 관리

AI 담당자와 추론 요청·응답 계약 조율 및 Cloud Run 추론 연계·FCM 변경사항의 팀 `dev` 통합

**Code:** [Inference API](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/ai_analysis/api/inference.py) · [Inference Celery Task](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/ai_analysis/tasks/inference.py) · [PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36)

> Queue Routing·상태 전이·재시도 설계: [04. 데이터 정합성 및 비동기 처리](../04-data-async/README.md)

---

### 03.4 Medication Safety & External Integration — DUR / CDS Hooks

식약처 DUR OpenAPI 기준정보의 PostgreSQL 저장·동기화 및 약품·성분 정보 기반 처방 안전성 검사 구성

CDS Hooks를 통한 Medication Safety 검사 결과와 임상 Workflow 연계

#### DUR Data Synchronization & Clinical Safety Flow

```mermaid
flowchart TD
    B["Celery Beat / Scheduled Task"] --> Q["RabbitMQ"]
    Q --> W["Celery Worker / DUR Sync"]
    W --> E["MFDS DUR OpenAPI"]
    E --> S["응답 처리 · 기준정보 저장 / 활성화"]
    S --> D[("PostgreSQL DUR Rules")]
    C["처방 / MEDM"] --> M["Medication Master / 성분 Mapping"]
    H["CDS Hooks"] --> K["Medication Safety Engine"]
    M --> K
    D --> K
    K --> R["안전성 검사 결과 / Alert"]
```

#### DUR OpenAPI & Local Data Management

- 식약처 DUR OpenAPI 연동 및 응답 데이터의 Local DB 저장 구조 구현
- 병용금기·용량주의·효능군중복·특정연령대금기·노인주의·임부금기·투여기간주의 기준정보를 관리하는 데이터 모델 및 규칙 활성화 정책 구성
- 관리 Command·Service·Celery Task를 통한 동기화 및 기준정보 활성화 경로 구성
- 병용금기(DDI)·용량주의(DOSE) 기준정보의 외부 API 응답, DB 저장 및 규칙 활성화 검증
- Celery Beat의 DUR 동기화 스케줄 구성: 매일 03:30(KST 설정 기준)

#### Medication Safety Rule Coverage

| Rule | 검사 유형 |
| :--- | :--- |
| `DDI` | 병용금기 |
| `DOSE` | 용량주의 |
| `DUPLICATE` | 효능군 중복 |
| `AGE` | 특정연령대 금기 |
| `ELDERLY` | 노인주의 |
| `PREGNANCY` | 임부금기 |
| `DURATION` | 투여기간주의 |
| `ALLERGY` | 환자 알레르기 관련 검사 |

> 약품·성분 Mapping과 DUR 규칙 데이터 모델·환자 정보 연계를 통한 검사 유형별 처리 경로 구성

#### CDS Hooks Integration

| Hook / API | Implementation |
| :--- | :--- |
| `order-select` | 처방 선택 단계의 Medication Safety 검사 연계 |
| `order-sign` | 처방 확정 단계의 안전성 검사 연계 |
| `stroke-patient-view` | 뇌혈관질환 환자 조회 관련 CDS API 구성 |
| **Discovery / Service Authentication** | CDS 서비스 확인 및 호출 인증 경계 구성 |

#### Validation Highlights

- DUR·Medication Safety 관련 Regression Test **15개 PASS** (PR #35)
- DDI·DOSE 외부 API 응답 및 기준정보 저장·활성화 확인
- MEDM → Medication Safety E2E 검증
- 투여기간 허용 범위 정상 처리 및 초과 시 `DURATION / MAJOR` Alert 확인

<details>
<summary><strong>Implementation Evidence — DUR / Medication Safety / CDS Hooks</strong></summary>

- [Medication Safety Module](https://github.com/brainCDSS/BrainCDSS/tree/dev/backend/apps/medication_safety)
- [DUR Synchronization Task](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/medication_safety/tasks/dur_sync.py)
- [CDS Hooks API](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/cdss/api/cds_hooks_views.py)
- [PR #35 — Clinical Backend / DUR Integration](https://github.com/brainCDSS/BrainCDSS/pull/35)

</details>

---

### 03.5 Implementation & Integration Evidence

| Engineering Area | Implementation / Integration Evidence |
| :--- | :--- |
| **Imaging · Surgical Planning** | [Implementation Commit](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2) |
| **DUR · Medication Safety · CDS Hooks** | [Integration PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) |
| **Assistant · MCP · Context / Access Control** | [Implementation Commit](https://github.com/brainCDSS/BrainCDSS/commit/a5460a939bcd73243b0a35377b2ba46ecff86ee9) |
| **Inference · FCM · Service Integration** | [Integration PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36) |

**Related Engineering Documentation:** [04. 데이터 정합성 및 비동기 처리](../04-data-async/README.md) · [05. Cloud 인프라 및 관측성](../05-cloud-observability/README.md) · [06. 트러블슈팅](../06-troubleshooting/README.md) · [07. 검증 및 코드 기여](../07-validation/README.md)

---

[← 02. 시스템 아키텍처](../02-architecture/README.md) · [BrainOn 목차](../README.md) · [04. 데이터 정합성 및 비동기 처리 →](../04-data-async/README.md)
