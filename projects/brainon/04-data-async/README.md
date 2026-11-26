[← BrainOn Overview](../README.md) · [Portfolio Home](../../../README.md) · [Original Team Repository](https://github.com/brainCDSS/BrainCDSS/tree/dev)

## 04. Database, Asynchronous Processing & Reliability

임상 데이터의 정합성과 장시간 작업의 분리·실패 복구를 함께 고려한 설계 — **PostgreSQL을 임상 데이터와 업무 상태의 기준 저장소(Source of Truth)로 사용하고, RabbitMQ와 Celery는 메시지 전달 및 작업 실행을 담당하도록 구성**

데이터 관계 검증, 트랜잭션, 동시성 제어, 작업 상태 전이 및 이벤트 재발행을 통해 임상 Workflow의 일관성과 운영 추적성 관리

| Concern | Core Implementation |
| :--- | :--- |
| **Data Integrity** | PostgreSQL · 참조 관계 검증 · `transaction.atomic()` · Row Lock · Version Validation · Audit |
| **Async Workloads** | RabbitMQ · Celery Queue Routing · Worker · Beat Schedule |
| **Event Processing** | PostgreSQL Outbox · Topic Exchange · Event Status · Retry |
| **Reliability & Traceability** | Analysis State History · Attempt Tracking · Failure Code · `request_id` · AuditLog |

### 04.1 Database & Data Integrity — 참조 정합성 및 동시성 제어

환자·진료(Encounter)·영상검사·AI 분석·수술계획·처방의 데이터 관계를 PostgreSQL에서 관리하고, 업무 처리 과정에서 참조 대상과 현재 상태를 함께 검증

#### Clinical Data Relationships

```mermaid
flowchart TD
    P["Patient"] --> E["Encounter"]
    E --> I["Imaging Study"]
    I --> A["AI Analysis"]
    E --> RX["Prescription"]
    P --> S["Surgical Planning"]
    E --> S
    I --> S
    A --> S
```

*임상 업무의 주요 데이터 연계 관계*

| Data Domain | Integrity Concern |
| :--- | :--- |
| **Patient / Encounter** | 환자와 진료 정보의 참조 관계 일관성 |
| **Imaging Study / AI Analysis** | 영상검사 및 분석 대상 데이터의 연관 관계 검증 |
| **Surgical Planning** | 환자·진료·영상·AI 분석 간 관계, 수정 가능 상태 및 Version 검증 |
| **Prescription** | 환자·진료·처방정보의 연계 및 Medication Safety 검사 |
| **Analysis State / Audit** | 업무 상태 변경, 분석 시도 및 주요 변경 이력 기록 |

#### Transaction & Concurrency Control

| Mechanism | Implementation | Purpose |
| :--- | :--- | :--- |
| **Referential Validation** | Service 계층에서 관련 임상 데이터의 관계 검증 | 서로 일치하지 않는 임상 데이터의 연계 방지 |
| **Atomic Transaction** | `transaction.atomic()`을 활용한 관련 변경 및 상태 이력의 저장 범위 관리 | 관련 DB 변경의 원자성 확보 |
| **Row-level Lock** | `select_for_update()`를 활용한 대상 행 잠금 | 경쟁하는 트랜잭션의 동시 변경 제어 |
| **Version Validation** | 현재 데이터 Version과 요청 Version 비교 | 오래된 데이터에 기반한 수정 충돌 감지 |
| **State Validation** | 확정·취소 등 업무 상태에 따른 수정 조건 검사 | 업무 상태에 맞는 변경만 처리 |
| **Audit History** | 수술계획 변경 전후 및 AI 분석 상태 전이 이력 기록 | 주요 변경 내역 및 작업 상태 추적 |

<details open>
<summary><strong>Surgical Planning — 데이터 관계 및 동시 수정 제어</strong></summary>

수술계획은 환자·진료·영상검사·AI 분석 정보와 연결되므로, 계획 생성·변경 시 관련 데이터의 관계 및 업무 상태를 확인하도록 구성  
변경 작업에서는 트랜잭션과 행 잠금, Version 검증을 활용하여 동시 수정 충돌 및 중복 생성 시도 제한

```mermaid
flowchart TD
    R["수술계획 변경 요청"] --> V{"임상 데이터 관계 검증"}
    V -->|검증 실패| E["요청 오류 처리"]
    V -->|검증 통과| T["Transaction / Row Lock"]
    T --> S{"업무 상태 및 Version 확인"}
    S -->|수정 제한 / 버전 충돌| C["409 Conflict 처리"]
    S -->|수정 가능| U["계획 변경"]
    U --> D["관련 데이터 저장 및 Audit 기록"]
```

*수술계획 변경 시 적용되는 주요 검증 및 동시성 제어 흐름*

- 환자·영상검사·진료·AI 분석의 참조 관계 검증
- 확정·취소 상태의 수정 제한 및 Version 불일치에 대한 `409 Conflict` 처리
- `transaction.atomic()`과 `select_for_update()` 기반 변경 범위 및 동시 수정 제어
- 주요 변경 전후 Audit 기록과 AI 분석 상태 이력 관리

**Code:** [Surgical Planning Transactional Service](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/surgical_planning/services/planning.py) · [AI Analysis State Management](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/ai_analysis/services/inference.py)

</details>

> 임상 API 및 수술계획 기능 구현: [03. Backend 및 AI 서비스 통합](../03-backend-ai/README.md)

---

### 04.2 Asynchronous Processing & Task Scheduling — 비동기 처리 및 작업 자동화

의료영상 AI 추론, 외부 기준정보 동기화, 알림과 같이 별도의 실행 시간이 필요한 작업을 HTTP 요청 처리에서 분리  
RabbitMQ로 작업을 전달하고, Celery Worker가 실행하며, Celery Beat로 주기 작업을 스케줄링하도록 구성

#### Message Broker / Worker / Domain Database

```mermaid
flowchart TD
    API["Django Backend"] --> MQ["RabbitMQ"]
    BEAT["Celery Beat"] --> MQ
    MQ --> Q1["brainon.inference"]
    MQ --> Q2["brainon.notifications"]
    MQ --> Q3["brainon.integrations"]
    MQ --> Q4["brainon.default"]
    Q1 --> IW["Inference Worker"]
    Q2 --> W["Celery Worker"]
    Q3 --> W
    Q4 --> W
    API <--> DB[("PostgreSQL / Domain State")]
    IW --> DB
    W --> DB
```

| Component | Responsibility |
| :--- | :--- |
| **RabbitMQ** | 메시지 전달 및 작업 유형별 Queue Routing |
| **Celery Worker** | 알림·외부 연동·공통 작업 실행 및 Retry 처리 |
| **Celery Inference Worker** | 의료영상 AI 추론 작업 실행 및 결과 연계 |
| **Celery Beat** | 설정된 실행 주기에 따라 정기 작업 발행 |
| **PostgreSQL** | 임상 데이터·분석 상태·작업 이력·Outbox 이벤트 등 업무 상태의 영속 저장 |

Celery Result Backend 대신 PostgreSQL 도메인 테이블을 사용하여 업무 상태 관리  
이를 통해 작업의 실행 상태와 임상 서비스에서 필요한 영속 데이터를 역할에 맞게 관리하도록 구성

#### Queue Routing

| Queue | Responsibility |
| :--- | :--- |
| `brainon.inference` | 의료영상 AI 추론 Orchestration |
| `brainon.notifications` | 예약·복약·사용자 알림 |
| `brainon.integrations` | Outbox·외부 기준정보 동기화 |
| `brainon.default` | 기본·공통 작업 |

작업 유형별로 Queue를 분리하고 추론 전용 Worker와 일반 Worker의 실행 흐름을 구분하여, 의료영상 분석과 일반 업무 작업의 실행 책임 분리

#### Scheduled Jobs — Celery Beat

| Scheduled Task | Schedule | Purpose |
| :--- | :--- | :--- |
| **Outbox Publish Scan** | 1분마다 | 발행 대기 및 실패 이벤트 재점검 |
| **Appointment Notification Check** | 10분마다 | 예약 알림 대상 확인 |
| **Medication Notification Check** | 1분마다 | 복약 알림 대상 확인 |
| **MFDS DUR Synchronization** | 매일 03:30 (KST) | 의약품 안전성 기준정보 동기화 |

스케줄은 Celery Beat 설정 기준이며, 실제 작업 실행은 RabbitMQ와 Celery Worker를 통해 처리하도록 구성

**Code:** [Queue Routing](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/config/celery_queues.py) · [Worker & Beat Settings](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/config/settings/base.py) · [Queue Layout](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/CELERY_RABBITMQ_QUEUES.md)

---

### 04.3 Outbox & Reliable Event Processing — 이벤트 발행 및 재처리

메시지 발행 대기 상태와 실패 이력을 PostgreSQL에 보존하는 Outbox 구조 구성  
이벤트의 발행 여부와 재시도 횟수를 DB에서 관리하고, 실패한 이벤트를 다시 확인하여 발행할 수 있도록 Celery Task 및 Beat 연계

#### Outbox Event Lifecycle

```mermaid
flowchart TD
    E["업무 이벤트"] --> D[("OutboxEvent / PostgreSQL")]
    D -->|PENDING / FAILED| S["재발행 대상 조회"]
    B["Celery Beat / 1분 주기"] --> S
    S --> T["Publish Task / Row Lock"]
    T --> M["RabbitMQ Topic Exchange"]
    M -->|발행 성공| P["PUBLISHED"]
    T -->|발행 실패| F["FAILED / Retry Count 갱신"]
    P --> D
    F --> D
    F -.->|Celery Retry| T
```

| Event Data / Status | Responsibility |
| :--- | :--- |
| **Event Type / Target / Payload** | 발행할 업무 이벤트의 유형·대상·전달 데이터 기록 |
| `PENDING` | 발행 대기 이벤트 관리 |
| `PUBLISHED` | 발행 성공 상태 기록 |
| `FAILED` | 발행 실패 상태 기록 및 재처리 대상 관리 |
| **Retry Count** | 발행 재시도 횟수 관리 |

<details>
<summary><strong>Publishing & Failure Recovery — 발행 및 실패 재처리</strong></summary>

- PostgreSQL에 이벤트 Type·대상·Payload·상태·Retry Count를 기록
- 발행 Task에서 `select_for_update()`를 활용해 동일 이벤트에 대한 동시 발행 시도를 제어
- RabbitMQ Topic Exchange에 메시지를 발행하고, 발행 성공 시 `PUBLISHED` 상태로 전환
- 발행 실패 시 `FAILED` 상태 및 Retry Count를 갱신하고 Celery Retry 경로를 연계
- Beat의 정기 작업으로 `PENDING` 및 `FAILED` 이벤트를 재점검하여 재발행 경로 구성

**Delivery Design:** 발행 상태의 영속화와 재발행을 중심으로 구성  
Broker 발행과 DB 상태 저장 사이의 장애 경계에서는 중복 메시지가 발생할 수 있으므로, 행 잠금은 동시 발행 제어에, 업무 상태 확인은 불필요한 재실행 제한에 각각 활용

</details>

**Code:** [Outbox Publishing & Retry](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/outbox_tasks.py)

---

### 04.4 AI Task Reliability & Traceability — 작업 상태·재시도·실패 추적

의료영상 AI 추론은 실행 시간과 외부 서비스 응답에 따라 작업 결과가 달라질 수 있으므로, 분석 상태를 PostgreSQL에서 관리하고 실행 시도 이력·재시도·최종 실패 정보 연계

#### Analysis State Flow

```mermaid
stateDiagram-v2
    [*] --> QUEUED
    QUEUED --> PROCESSING: 작업 실행
    PROCESSING --> COMPLETED: 결과 검증 및 저장
    PROCESSING --> RETRYING: 재시도 가능한 오류
    RETRYING --> PROCESSING: 재실행
    PROCESSING --> FAILED: 최종 실패
    COMPLETED --> [*]
    FAILED --> [*]
```

*주요 AI 분석 처리 상태 흐름*

| Analysis State | Responsibility |
| :--- | :--- |
| `QUEUED` | 분석 요청 및 실행 대기 상태 |
| `PROCESSING` | Worker의 분석 작업 실행 상태 |
| `RETRYING` | 재시도 가능한 오류에 대한 재실행 대기 및 이력 관리 |
| `COMPLETED` | 검증된 분석 결과 저장 및 완료 상태 관리 |
| `FAILED` | 최종 실패 상태 및 Failure Code 기록 |

#### Execution & Recovery Controls

| Control | Implementation |
| :--- | :--- |
| **Execution Guard** | 작업 실행 전 현재 분석 상태 확인 및 Row Lock 활용으로 불필요한 재실행 제한 |
| **Attempt Tracking** | 작업 시도 횟수 및 Attempt 이력 기록 |
| **Retry Handling** | 재시도 가능한 추론 오류에 제한된 Celery Retry 적용 |
| **Result Validation** | 추론 결과 검증 및 PostgreSQL 저장, 분석 상태 갱신 |
| **Final Failure Handling** | Failure Code·AuditLog·의료진/관리자 알림 연계 |

#### Request Correlation — HTTP to Async Task

```mermaid
flowchart LR
    H["HTTP Request"] --> R["request_id"]
    R --> T["Celery Task Header"]
    T --> W["Inference Worker"]
    W --> A["Analysis / AuditLog"]
```

최초 HTTP 요청에서 생성된 `request_id`를 Celery 작업 Header와 분석 Audit에 이어 전달하여, 사용자 요청과 비동기 작업의 처리 이력을 동일한 요청 식별자 기준으로 조사할 수 있도록 구성

**Code:** [Celery Inference Task](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/ai_analysis/tasks/inference.py) · [State Transition Service](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/ai_analysis/services/inference.py)

> 운영 지표·로그·Audit 추적 구조: [05. Cloud 인프라 및 관측성](../05-cloud-observability/README.md)

---

### 04.5 Implementation Evidence — 구현 및 검증 근거

| Engineering Area | Source |
| :--- | :--- |
| **Transaction / Concurrency** | [Surgical Planning Service](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/surgical_planning/services/planning.py) · [Implementation Commit](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2) |
| **Queue / Worker / Beat** | [Queue Routing](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/config/celery_queues.py) · [Settings](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/config/settings/base.py) |
| **Outbox / Retry** | [Outbox Publishing & Retry](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/outbox_tasks.py) |
| **AI State / Attempt / Failure** | [Inference Task](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/ai_analysis/tasks/inference.py) · [State Management](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/ai_analysis/services/inference.py) |

<details>
<summary><strong>Architecture Decisions & Integration Records</strong></summary>

- [ADR-003 · RabbitMQ / PostgreSQL responsibility](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/decisions/ADR-003-rabbitmq-without-redis.md)
- [RabbitMQ & Celery Queue Layout](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/CELERY_RABBITMQ_QUEUES.md)
- [PR #35 · Clinical Backend / DUR Integration](https://github.com/brainCDSS/BrainCDSS/pull/35)
- [PR #36 · Assistant / MCP / Inference Integration](https://github.com/brainCDSS/BrainCDSS/pull/36)

</details>

**Related Engineering Documentation:** [06. 트러블슈팅](../06-troubleshooting/README.md) · [07. 검증 및 코드 기여](../07-validation/README.md)

---

[← 03. Backend 및 AI 서비스 통합](../03-backend-ai/README.md) · [BrainOn 목차](../README.md) · [05. Cloud 인프라 및 관측성 →](../05-cloud-observability/README.md)
