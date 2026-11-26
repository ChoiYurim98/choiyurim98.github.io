[← BrainOn Overview](../README.md) · [Portfolio Home](../../../README.md) · [Original Team Repository](https://github.com/brainCDSS/BrainCDSS/tree/dev)

## 06. Engineering Challenges & Troubleshooting

**Cloud Infrastructure · Observability · Reliability · Backend Integration**

클라우드 통신 경로 분석부터 운영 장애 추적, 비동기 작업 안정성, 임상 데이터 정합성 및 코드 통합까지 7개 기술적 문제 해결·설계 개선 사례

| Engineering Cases | Connectivity | Medication Safety |
| :---: | :---: | :---: |
| **07 Cases** | **HTTP 200** | **15 PASS** |
| 문제 해결 및 설계 개선 | 커스텀 도메인 · Health API | PR #35 회귀 테스트 |

### Engineering Challenges at a Glance

| Case / Problem | Resolution | Outcome |
| :--- | :--- | :--- |
| [**01 · VPC 통신**](#case-01)<br>Cloud Run·VM·DB 통신 경로 차이 | HTTPS LB·VPC Egress 점검·PSA 생성 | HTTP `200` · Broker 연결 로그 · PSA 생성 |
| [**02 · 오류 추적**](#case-02)<br>UUID 기반 사용자 오류 문의 | `ERR-` 코드와 `request_id` 연계 | 요청 단위 장애 조사 경로 구현 |
| [**03 · 부분 실패 감지**](#case-03)<br>HTTP `2xx` 내부 의존성 오류 | 의존성 상태 별도 분류 | Metrics·Logs·Audit 연계 |
| [**04 · 비동기 안정성**](#case-04)<br>장시간 작업·발행 및 실행 실패 | Queue·Retry·Outbox 구성 | 업무 상태 영속화 및 재처리 경로 |
| [**05 · MCP 접근 제어**](#case-05)<br>환자 선택을 전제로 한 질문 처리 | Patient / Global Context 분리 | 질문 유형별 접근 조건 개선 |
| [**06 · 데이터 정합성**](#case-06)<br>참조 불일치·동시 수정 위험 | Transaction·Row Lock·Version 검증 | 데이터 변경 및 충돌 제어 |
| [**07 · Git 통합**](#case-07)<br>병합 충돌·API 우선순위 문제 | 코드 통합·URL Routing 정리 | PR #35 `dev` 병합 |

---

### Detailed Engineering Cases

문제 상황 · 원인 분석 · 개선 과정 · 검증 결과 · 코드 증빙

<a id="case-01"></a>
<details>
<summary><strong>Case 01 · Cloud Infrastructure & VPC Connectivity</strong></summary>

**Cloud Run·Compute Engine·Cloud SQL 간 통신 경로 분석 및 접근 구조 구성**

#### Problem & Root Cause Analysis — 문제 상황 및 원인 분석

Backend·RabbitMQ/Celery·Cloud SQL·AI 서비스의 실행 환경이 서로 달라 사용자 진입 경로, 내부 작업 전달, DB 접근, 외부 API 호출의 네트워크 조건을 각각 확인해야 하는 상황

| 점검 당시 구성 | 확인한 설정 | 분석 |
| :--- | :--- | :--- |
| Backend Cloud Run | `default` VPC / Direct VPC Egress / `private-ranges-only` | 사설 IP 대상 트래픽의 VPC 경로 확인 |
| RabbitMQ VM | `default` VPC의 사설 IP | Backend 및 Worker의 Broker 연결 대상·포트·인증 조건 점검 |
| 기존 Cloud SQL (`brainon-cdss`) | Public IP 사용 구성 | 공개 IP 연결과 DB 사설 연결 경로 구분 |
| 별도 `brainon-vpc` | 초기 Private Service Access 연결 구성 전 | Cloud SQL Private IP 전환에 필요한 선행 네트워크 구성 |
| 외부 API | 식약처 DUR 등 외부 서비스 호출 | 내부 사설 통신과 외부 Outbound 경로 분리 |

**핵심 원인**

- Cloud Run Ingress와 Egress의 역할 차이 및 서비스별 접근 조건
- `private-ranges-only`의 사설 IP 대상 VPC 경로와 공개 IP 대상 통신 경로의 차이
- `default`와 `brainon-vpc` 간 네트워크 구성 차이 및 Cloud SQL 사설 접속 선행 조건
- 애플리케이션 설정, 네트워크 경로, 서비스 포트, 인증을 구분한 연결 분석 필요

#### Resolution — 경로별 구성 및 조치

```mermaid
flowchart TD
    U["Web / Mobile"] --> LB["HTTPS Load Balancer / URL Map"]
    LB -->|"/"| FE["Frontend Cloud Run / NEG"]
    LB -->|"/api/*"| BE["Backend Cloud Run / NEG"]
    BE -->|"Direct VPC Egress"| V["default VPC / private-ranges-only"]
    V -.->|"Broker 연결 조건 점검"| MQ["RabbitMQ VM / Private IP"]
    W["Celery Worker"] -->|"Broker 연결 로그 확인"| MQ
    BE -->|"기존 Public IP 구성"| DB[("Cloud SQL: brainon-cdss")]
    PSA["brainon-vpc / PSA 연결 생성"] -.->|"Private IP 전환 준비"| DB
    W -.->|"Outbound 조건 점검"| DUR["MFDS DUR OpenAPI"]
```

*인프라 점검 당시의 연결 구성과 후속 사설 연결 준비 경로*

| Step | Engineering Action |
| :--- | :--- |
| **01 — External Entry** | 커스텀 도메인, HTTPS Load Balancer, URL Map 및 Serverless NEG 구성으로 Frontend·Backend 요청 분기 |
| **02 — Runtime Inspection** | Cloud Run 네트워크·Revision 설정과 VM의 컨테이너·서비스 상태 확인 |
| **03 — Broker Connectivity** | Backend/Worker의 RabbitMQ 연결 대상·포트·인증 설정 확인 및 Celery 연결 로그 점검 |
| **04 — Database Networking** | 기존 Cloud SQL Public IP 구성 확인, `brainon-vpc`의 Private Service Access 연결 생성 |
| **05 — External Egress** | DUR OpenAPI 호출과 내부 통신을 구분하고 Cloud NAT 적용 조건 및 Outbound 경로 검토 |

**Validation — 구성 및 연결 확인 결과**

| Check | Recorded Result |
| :--- | :--- |
| Custom Domain | 서비스 화면 HTTP `200` |
| Backend Health | `/api/v1/health/` HTTP `200` |
| RabbitMQ / Celery | Worker의 Broker 연결 로그 확인 |
| Private Service Access | `brainon-vpc`의 PSA 연결 생성 확인 |

**Evidence:** [GCP Templates](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/gcp) · [Inference Deployment Guide](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/INFERENCE_CLOUD_RUN_DEPLOYMENT.md) · [PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36)

> 인프라 구성 및 운영 점검: [05. Cloud 인프라 및 관측성](../05-cloud-observability/README.md)

</details>

<a id="case-02"></a>
<details>
<summary><strong>Case 02 · Request Tracing & Error Tracking</strong></summary>

**사용자 오류 화면과 내부 요청·감사 기록의 추적 경로 연결**

**Problem**

> 내부 `request_id`의 UUID는 시스템 간 요청 연계에 적합하지만, 사용자 오류 문의 시 전달하기에는 길고 복잡한 식별자

**Root Cause & Analysis**

> 사용자 오류 표시와 운영 추적의 목적 차이, HTTP 오류 응답·구조화 로그·AuditLog·비동기 작업 사이의 요청 연계 필요

**Resolution**

| 구성 요소 | 개선 내용 |
| :--- | :--- |
| Correlation Middleware | `X-Request-ID`를 기준 요청 식별자로 유지하고 `X-Trace-ID` 호환 연계 |
| Error Response | 사용자용 `ERR-` 형식 Tracking Code 및 오류 응답 연계 |
| Structured Log | 서비스·Route·Status·Duration·Request ID 기록 |
| Async / Assistant | Celery Task Header 및 Assistant/MCP Context로 요청 식별자 전달 |
| Audit / Admin | 요청 식별자 기반 감사 기록 검색 및 관리자 화면 연계 |

```mermaid
flowchart LR
    U["사용자 오류 화면"] --> E["ERR- Tracking Code"]
    E --> R["내부 request_id 연계"]
    R --> L["Structured Logs"]
    R --> A["AuditLog"]
    R --> T["Celery / AI 처리 이력"]
    L --> I["운영자 오류 조사"]
    A --> I
    T --> I
```

**Implementation Result**

> 사용자 문의에 표시된 오류 코드에서 내부 요청 식별자 및 관련 처리 이력을 조사할 수 있는 코드 경로 구성

**Evidence:** [Request Tracking Middleware](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/middleware.py) · [Tracking Code Implementation](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/tracking.py) · [Audit Request Tracking Commit](https://github.com/brainCDSS/BrainCDSS/commit/4a9e70ece4b55258cab8541f555f3173bc829f53)

</details>

<a id="case-03"></a>
<details>
<summary><strong>Case 03 · Partial Failure Detection</strong></summary>

**HTTP 2xx 응답에 가려진 하위 서비스 오류의 운영 신호 분리**

**Engineering Challenge**

> HTTP 요청이 정상 응답을 반환하더라도 응답 내부의 외부 연동 또는 하위 서비스 처리 결과에서 실패·시간 초과·성능 저하가 발생할 수 있는 구조

| 관측 기준 | 확인 대상 |
| :--- | :--- |
| HTTP Status | 요청 자체의 응답 상태 및 처리시간 |
| Dependency Result | 하위 서비스의 업무 처리 결과 및 오류 상태 |

**Resolution**

```mermaid
flowchart TD
    R["API Response"] --> H["HTTP Status / Latency"]
    R --> D["Dependency Result"]
    H --> HM["HTTP Metrics"]
    D --> C{"Dependency 상태 분류"}
    C -->|"정상"| N["정상 처리"]
    C -->|"FAILED / TIMEOUT / DEGRADED / PARTIAL_FAILURE"| O["Dependency Observability"]
    O --> P["Prometheus Counter"]
    O --> L["Structured Warning Log"]
    O --> A["DEPENDENCY_DEGRADED Audit"]
```

| 개선 영역 | 구현 내용 |
| :--- | :--- |
| State Classification | `FAILED`·`TIMEOUT`·`DEGRADED`·`PARTIAL_FAILURE`를 별도 운영 신호로 분류 |
| Metrics | 의존성 오류 Counter 및 기존 HTTP Metrics 연계 |
| Logs | 구조화 Warning Log를 통한 이상 처리 정보 기록 |
| Audit | `DEPENDENCY_DEGRADED` 감사 이벤트 구성 |
| Visualization | API·Async·Infrastructure·Audit·Incidents 대시보드와 운영 신호 연결 |

**Implementation Result**

> HTTP 요청의 정상 응답과 내부 의존성의 이상 상태를 독립적으로 관측하고, 지표·로그·감사 기록을 활용할 수 있는 오류 분석 경로 마련

**Evidence:** [Dependency Observability](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/dependency_observability.py) · [Operations Monitoring Commit](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6)

</details>

<a id="case-04"></a>
<details>
<summary><strong>Case 04 · Asynchronous Processing & Reliability</strong></summary>

**장시간 작업의 분리 및 비동기 실패·재처리 설계**

**Engineering Challenge**

> 의료영상 AI 추론·예약/복약 알림·DUR 기준정보 동기화의 실행 시간과 실패 조건이 서로 다른 환경에서 HTTP 응답 처리와 장시간 작업 실행을 분리하고, 실패 이후에도 업무 상태를 확인할 수 있는 구조 필요

**Design Analysis & Resolution**

| Risk / Challenge | Engineering Response |
| :--- | :--- |
| 장시간 작업과 HTTP 응답의 결합 | RabbitMQ/Celery 기반 작업 분리 및 추론 전용 Queue·Worker 구성 |
| 작업 처리 상태의 지속 관리 | Celery Result Backend 대신 PostgreSQL 도메인 테이블 기반 상태 관리 |
| 재시도 가능한 추론 오류 | 제한된 Celery Retry, Attempt 이력 및 상태 전이 관리 |
| 반복 실행 및 중복 전달 | 현재 분석 상태 확인 및 Row Lock 활용 |
| 이벤트 발행 실패 | Outbox `FAILED` 상태와 Retry Count 기록, Beat 재점검 및 재발행 |
| 최종 실패 조사 | Failure Code·AuditLog·의료진/관리자 알림 및 `request_id` 연결 |

```mermaid
stateDiagram-v2
    [*] --> QUEUED
    QUEUED --> PROCESSING: Worker 실행
    PROCESSING --> COMPLETED: 결과 검증 및 저장
    PROCESSING --> RETRYING: 재시도 가능 오류
    RETRYING --> PROCESSING: 재실행
    PROCESSING --> FAILED: 최종 실패
```

**Delivery Design** — DB에 이벤트 상태를 보존하고 행 잠금으로 동시 발행 시도 제어 · Broker 발행과 DB 상태 저장 사이의 장애 경계에서 발생 가능한 중복 전달 고려 · AI 분석 작업은 현재 업무 상태 확인으로 불필요한 재실행 제한

**Implementation Result**

작업 전달·실행·업무 상태 저장의 책임 분리 및 Outbox 발행 대기/실패 이벤트의 주기적 재점검 경로 구성

**Evidence:** [Queue Routing](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/config/celery_queues.py) · [Outbox Publishing & Retry](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/outbox_tasks.py) · [Inference Task](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/ai_analysis/tasks/inference.py) · [Queue Layout](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/CELERY_RABBITMQ_QUEUES.md) · [PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36)

> 작업 상태 및 재처리 설계: [04. 데이터 정합성 및 비동기 처리](../04-data-async/README.md)

</details>

<a id="case-05"></a>
<details>
<summary><strong>Case 05 · AI Assistant & MCP Access Control</strong></summary>

**환자 미선택 질문과 환자별 임상정보 조회의 Context 제약 개선**

**Problem & Root Cause**

> 초기 Assistant 요청 흐름에서 `patient_id`와 환자 접근 범위를 요구하여 일반 질문 및 전체 업무 현황 조회까지 특정 환자 Context를 전제로 처리하는 제약 발생
> 환자별 임상정보 조회에 필요한 검증 조건과 환자 선택이 필요하지 않은 질문의 입력 조건이 결합된 요청 구조

**Resolution — Context-aware Tool Routing**

| Request Type | Before | After |
| :--- | :--- | :--- |
| General Question | 환자 Context 전제 | 환자 미선택 질문 처리, Gemini 응답 |
| Patient Tools | 공통 환자 Context 요구 | `patient_id`·`patient_scope` 기반 검증 |
| Global Tools | 공통 환자 Context 요구 | Tool별 Role 검증 및 전체 업무 조회 |

```mermaid
flowchart TD
    U["Assistant Request"] --> G["Django Gateway / Actor / Role / Scope"]
    G --> T{"Question Type"}
    T -->|"일반 질문"| AI["Vertex AI Gemini"]
    T -->|"환자별 조회"| P["Patient ID / Patient Scope 검증"]
    T -->|"전체 업무 조회"| R["Global Tool / Role 검증"]
    P --> M["MCP Registry / Tool Allowlist"]
    R --> M
    M --> D["Django Internal Read-only API"]
    D --> AI
    AI --> O["Assistant Response"]
```

- Django Gateway에서 인증 사용자를 기준으로 Actor·Role·Patient Scope 구성
- 질문 유형에 따른 규칙 기반 MCP Tool 선택 및 환자 미선택 일반 질문 처리
- Patient Tool의 환자 접근 범위와 Global Tool의 역할 조건 분리
- MCP Registry의 Tool 허용 조건 재검증 및 인증된 Django Internal API 조회 경로 유지
- `request_id`·`trace_id` 기반 서비스 간 요청 연계

**Verification**

| Check | Implementation / Verification Record |
| :--- | :--- |
| General Question | 환자 Context 없는 질문 처리 및 불필요한 MCP 호출 생략 로직 구현 |
| Patient Tool | 환자 식별자·접근 범위 검증 유지 |
| Global Tool | 역할별 조회 조건 분리 |
| Test Coverage | MCP Client·Registry 관련 테스트 코드 추가 |

**Evidence:** [MCP Routing & Request Tracking Commit](https://github.com/brainCDSS/BrainCDSS/commit/a5460a939bcd73243b0a35377b2ba46ecff86ee9) · [Assistant Chat Flow](https://github.com/brainCDSS/BrainCDSS/blob/dev/assistant-service/src/flows/chat.ts) · [MCP Tool Registry](https://github.com/brainCDSS/BrainCDSS/blob/dev/mcp-server/src/tools/registry.py) · [ADR-004](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/decisions/ADR-004-mcp-through-backend-api.md)

</details>

<a id="case-06"></a>
<details>
<summary><strong>Case 06 · Data Integrity & Concurrency</strong></summary>

**Surgical Planning의 임상 데이터 참조 정합성 및 동시 수정 제어**

**Engineering Challenge**

> 수술계획이 Patient·Encounter·Imaging Study·AI Analysis를 참조하는 구조에서 잘못된 데이터 연계, 동시 수정 충돌, 확정·취소 상태의 변경 시도 제어 필요

| Data Risk | Engineering Control |
| :--- | :--- |
| 서로 일치하지 않는 환자·진료·영상·AI 분석 참조 | Service 계층의 참조 관계 검증 |
| 관련 데이터의 일부 변경 | `transaction.atomic()` 기반 변경 범위 관리 |
| 동시에 발생하는 데이터 수정 | `select_for_update()` 기반 대상 행 잠금 |
| 오래된 Version을 사용한 변경 요청 | 현재 Version 비교 및 `409 Conflict` 처리 |
| 확정·취소된 수술계획 수정 | 업무 상태에 따른 변경 제한 |
| 변경 이력 확인 | 주요 변경 전후 Audit 기록 |

```mermaid
flowchart TD
    R["수술계획 변경 요청"] --> V{"임상 참조 관계 검증"}
    V -->|"실패"| E["요청 오류 처리"]
    V -->|"통과"| T["Transaction / Row Lock"]
    T --> C{"업무 상태 / Version 검증"}
    C -->|"Version 충돌"| H["409 Conflict 처리"]
    C -->|"변경 제한"| E
    C -->|"통과"| U["계획 변경"]
    U --> DB["관련 데이터 저장 및 Audit 기록"]
```

**Implementation Result**

> 임상 관계와 업무 상태를 검증한 데이터 변경 경로 구성 및 동시 수정·중복 생성 시도 제어

**Evidence:** [Surgical Planning Service](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/surgical_planning/services/planning.py) · [Implementation Commit](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2)

> 참조 정합성 및 동시성 제어: [04. 데이터 정합성 및 비동기 처리](../04-data-async/README.md)

</details>

<a id="case-07"></a>
<details>
<summary><strong>Case 07 · Git Integration & API Routing</strong></summary>

**Surgical Planning 병합 충돌 및 Generated/Fallback API 우선순위 정리**

**Problem & Root Cause**

> Backend·Frontend·AI 담당자의 병렬 개발 이후 최신 `dev` 변경사항을 개인 작업 브랜치에 통합하는 과정에서 Surgical Planning 관련 Permission·Serializer·View·Service 및 URL 설정의 변경 충돌 발생
> 실제 구현 API와 Generated/Fallback API가 공존하는 URL 등록 구조에서 실제 비즈니스 로직이 우선 호출되도록 정리할 필요

**Resolution**

| Step | Engineering Action |
| :--- | :--- |
| 01 — Branch Integration | 최신 `dev` 변경사항 반영 및 충돌 파일 확인 |
| 02 — Conflict Analysis | Permission·Serializer·View·Service의 변경 내용 및 API 계약 비교 |
| 03 — Implementation Merge | 검증된 Surgical Planning 구현을 기준으로 충돌 해결 및 변경사항 통합 |
| 04 — Routing Correction | `config/urls.py`에서 실제 구현 API가 Generated/Fallback보다 우선 처리되도록 등록 순서 정리 |
| 05 — Integration Verification | Django Check·Migration 검사·변경사항 검토 및 관련 회귀 테스트 수행 |
| 06 — Pull Request | PR #35 생성 및 `dev` 브랜치 병합 |

**Validation — PR #35 통합 검증 기록**

| Check | Recorded Result |
| :--- | :--- |
| Surgical Planning | 충돌 해결 및 Backend 변경사항 점검 |
| Django System Check | `python manage.py check` 정상 |
| Migration Check | `python manage.py makemigrations --check --dry-run` 정상 |
| Git Diff Check | `git diff --check` 정상 |
| DUR / Medication Safety | 관련 Regression Test **15개 PASS**, MEDM E2E 검증 |
| Pull Request | PR #35 `dev` 병합 완료 |

**Evidence:** [PR #35 — Backend Integration & Merge Conflict Resolution](https://github.com/brainCDSS/BrainCDSS/pull/35) · [Surgical Planning Implementation](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2)

</details>

---

**Related Engineering Documentation:**
> [03. Backend 및 AI 서비스 통합](../03-backend-ai/README.md) · [04. 데이터 정합성 및 비동기 처리](../04-data-async/README.md) · [05. Cloud 인프라 및 관측성](../05-cloud-observability/README.md) · [07. 검증 및 코드 기여](../07-validation/README.md)

---

[← 05. Cloud 인프라 및 관측성](../05-cloud-observability/README.md) · [BrainOn 목차](../README.md) · [07. 검증 및 코드 기여 →](../07-validation/README.md)
