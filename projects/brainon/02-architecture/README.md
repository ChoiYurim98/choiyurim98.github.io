[← BrainOn Overview](../README.md) · [Portfolio Home](../../../README.md) · [Original Team Repository](https://github.com/brainCDSS/BrainCDSS/tree/dev)

## 02. System Architecture & Engineering Decisions

**Django를 임상 Workflow의 중심에 두고, 데이터 저장·비동기 작업·AI 서비스·운영 관측성의 책임을 분리**했습니다. 도메인별 업무 로직은 하나의 Backend에서 관리하고, 장시간 작업과 AI 서비스는 독립적인 실행 경로로 연결했습니다.

### 02.1 System Architecture — 전체 시스템 구성

```mermaid
flowchart TB
    WEB["Web Browser"] --> ENTRY["HTTPS Entry / URL Routing"]
    APP["Flutter Apps"] --> ENTRY
    ENTRY -->|"/"| FE["React Frontend"]
    ENTRY -->|"/api/*"| API["Django / DRF Backend"]

    subgraph DATA["Data & Asynchronous Processing"]
        DB[("PostgreSQL / Cloud SQL")]
        MQ["RabbitMQ"]
        BEAT["Celery Beat"]
        WORKER["Celery Workers"]
        BEAT --> MQ
        MQ --> WORKER
        WORKER <--> DB
    end

    API <--> DB
    API -->|"Task Publish"| MQ

    subgraph AI["AI Services"]
        INFER["FastAPI Inference"]
        GCS[("GCS / AI Artifacts")]
        AST["Assistant Service"]
        MCP["MCP Clinical Tools"]
        INFER <--> GCS
        AST -->|"Selected Tool Call"| MCP
    end

    WORKER <-->|"Inference Request / Result"| INFER
    API <-->|"Assistant Request / Response"| AST
    MCP -->|"Authenticated Read-only API"| API

    subgraph EXT["External Services"]
        DUR["MFDS DUR OpenAPI"]
        GEMINI["Vertex AI Gemini"]
        FCM["Firebase Cloud Messaging"]
    end

    WORKER --> DUR
    AST --> GEMINI
    WORKER --> FCM
    FCM -.-> APP
    FCM -.-> WEB

    subgraph OBS["Observability"]
        PROM["Prometheus"]
        ALLOY["Grafana Alloy"]
        LOKI["Loki"]
        GRAF["Grafana"]
        ALLOY --> LOKI
        GRAF -->|"Metrics Query"| PROM
        GRAF -->|"Log Query"| LOKI
    end

    API -.->|"Metrics Endpoint"| PROM
    WORKER -.->|"Task Metrics"| PROM
    WORKER -.->|"Container Logs"| ALLOY
    API -.->|"AuditLog"| DB
```

위 구성도는 서비스 간 **논리적 요청·데이터 흐름**을 중심으로 표현했습니다. GCP 실행 환경과 네트워크 연결 구성은 02.5에서 정리했습니다.

### 02.2 Service Responsibilities — 서비스별 역할 및 책임

| Component | Responsibility |
| :--- | :--- |
| **React / Flutter** | 의료진 Web 및 모바일 서비스, HoDoc 환자용 앱의 사용자 인터페이스와 API 요청·결과 표시 |
| **HTTPS Entry / Routing** | HTTPS 사용자 요청 수신 및 Frontend·Backend 경로 분기 |
| **Django / DRF** | 임상 도메인 API, 비즈니스 로직, 인증·권한, 데이터 검증, AI 및 비동기 작업 연계 |
| **PostgreSQL / Cloud SQL** | 환자·진료·영상·처방 데이터, 업무 상태, 작업 이력, Outbox 및 AuditLog 관리 |
| **RabbitMQ** | 비동기 Task 메시지 전달 및 Queue Routing |
| **Celery Worker / Beat** | AI 추론·알림·외부 기준정보 동기화 작업 실행 및 주기 작업 스케줄링 |
| **FastAPI Inference / GCS** | 의료영상 AI 추론 실행 및 분석 Artifact 저장·연계 |
| **Assistant / MCP** | 질문 처리, 필요한 Clinical Tool 선택, 인증된 Backend API를 통한 임상정보 조회 |
| **External APIs** | 식약처 DUR 기준정보, Vertex AI Gemini 응답 생성, FCM 알림 전달 |
| **Prometheus / Alloy / Loki / Grafana** | 운영 지표·로그 수집, 저장 및 대시보드 기반 상태 확인 |

### 02.3 Engineering Decisions — 핵심 설계 의사결정

| Design Decision | Reasoning |
| :--- | :--- |
| **Modular Monolith** | Django 내부에서 임상 도메인별 API·Service 경계를 분리하여 인증·권한, 업무 상태 및 데이터 관계를 일관되게 관리하고 서비스 간 분산 트랜잭션 부담을 줄임 |
| **RabbitMQ + Celery** | 장시간 추론·알림·외부 연동 작업을 HTTP 요청 처리에서 분리하고 작업 특성에 따라 Queue 및 Worker를 구성 |
| **PostgreSQL as Source of Truth** | 임상 데이터와 작업의 영속 상태·이력·Outbox를 PostgreSQL에서 관리하고 RabbitMQ는 메시지 전달에 집중. Celery Result Backend 미사용 |
| **Separate AI Services** | 의료영상 추론과 Assistant를 Django 외부 서비스로 분리하여 임상 업무 로직과 AI 실행 환경의 책임을 구분하고 API 계약 기반으로 연계 |
| **Network & Access Control** | HTTPS 단일 사용자 진입점과 URL Routing을 구성하고, 서비스별 VPC 접근·DB 접속·외부 API Egress 조건을 구분 |
| **Controlled Clinical Access** | MCP의 임상정보 조회를 인증된 Django Internal API로 연결하여 Backend의 Actor·Role·Patient Scope 기반 접근 조건을 적용 |
| **Traceability by Design** | HTTP·Celery·Assistant·Audit에 요청 식별자를 연계하고 Metrics·Logs·오류 Tracking Code를 활용하여 요청 및 장애 조사 경로 구성 |

### 02.4 Service Interaction & Data Flow — 주요 처리 경로

| Flow | Request / Data Path | Engineering Focus |
| :--- | :--- | :--- |
| **Clinical API** | Client → HTTPS Routing → Django → PostgreSQL → API Response | 도메인 로직, 인증·권한 및 데이터 정합성 |
| **AI Inference** | Django → RabbitMQ → Celery Worker → FastAPI → 결과 및 작업 상태 저장 | 장시간 작업 분리, 상태·재시도·실패 관리 |
| **AI Assistant** | Django Gateway → Assistant → 필요 시 MCP → Django Internal API → Gemini 응답 | 질문별 Tool Routing, Actor·Role·Patient Scope |
| **DUR Integration** | Celery Beat → RabbitMQ → Worker → MFDS OpenAPI → Local DB → Medication Safety | 기준정보 동기화와 진료 시점 안전성 검사 분리 |
| **Notification** | RabbitMQ → Celery Worker → FCM → Web / Mobile | 비동기 알림 전달 및 서비스 연계 |
| **Operational Trace** | HTTP Request → `request_id` → AuditLog / Task Header / Structured Logs | 사용자 오류 코드와 내부 요청·작업 추적 연계 |

**Related Engineering Documentation**

- [03. Backend 및 AI 서비스 통합](../03-backend-ai/README.md) — 임상 API, Assistant/MCP, Inference 및 DUR 연동
- [04. 데이터 정합성 및 비동기 처리](../04-data-async/README.md) — 트랜잭션, 작업 상태, Queue 및 Outbox

### 02.5 GCP Deployment & Network Architecture — 배포 및 네트워크 구조

Cloud Run의 HTTP 서비스, Compute Engine VM의 비동기 실행 환경, Cloud SQL의 데이터 저장 환경을 연결했습니다. 사용자 진입 경로와 서비스 간 사설 IP 접근, DB 접속 및 외부 API 호출을 구분하여 구성·점검했습니다.

#### Deployment Components

| GCP Component | Configuration / Role |
| :--- | :--- |
| **HTTPS Load Balancer** | 커스텀 도메인 HTTPS 진입점, URL Map 기반 `/` 및 `/api/*` 경로 분기 |
| **Serverless NEG / Cloud Run** | Load Balancer와 Frontend·Django Backend 서비스 연계, Cloud Run Inference 서비스 통합 |
| **Compute Engine VM / Docker** | RabbitMQ·Celery Worker·Beat 등 비동기 처리 환경 구성 |
| **Cloud SQL (PostgreSQL)** | 임상 데이터 및 작업 상태 저장, DB 연결 설정과 사설 IP 전환 준비 |
| **VPC / Direct VPC Egress** | Backend Cloud Run의 사설 IP 대상 통신 경로 구성 및 서비스 접근 조건 점검 |
| **Private Service Access (PSA)** | Cloud SQL Private IP 구성을 위한 `brainon-vpc`의 연결 생성 |
| **Cloud Storage** | 의료영상 AI 분석 Artifact 저장·연계 |

#### Network Configuration — 구성·점검 당시의 통신 경로

```mermaid
flowchart TD
    USER["Web / Mobile"] --> LB["HTTPS Load Balancer / URL Map"]
    LB -->|"/ · Serverless NEG"| FE["Frontend Cloud Run"]
    LB -->|"/api/* · Serverless NEG"| BE["Backend Cloud Run"]

    BE -->|"Direct VPC Egress"| VPC["default VPC / private-ranges-only"]
    VPC -.->|"사설 IP 통신 경로 점검"| MQ["Compute Engine VM / RabbitMQ"]
    MQ --> WK["Celery Workers"]
    BE -->|"기존 Public IP 연결 구성"| SQL[("Cloud SQL PostgreSQL")]
    WK -.->|"추론 서비스 연계"| INF["Cloud Run Inference"]

    PVPC["brainon-vpc"] --> PSA["Private Service Access 생성"]
    PSA -.->|"Private IP 전환 준비"| SQL
```

| Network Path | Configuration / Verification |
| :--- | :--- |
| **User → Load Balancer → Cloud Run** | Serverless NEG·URL Map 구성, 커스텀 도메인 및 `/api/v1/health/` HTTP `200` 응답 확인 |
| **Backend → VM / RabbitMQ** | `default` VPC의 Direct VPC Egress(`private-ranges-only`), VM 사설 IP·포트·인증 조건 점검, Celery의 RabbitMQ 연결 로그 확인 |
| **Backend → Cloud SQL** | 기존 Public IP 연결 구성 확인, `brainon-vpc`에 PSA를 생성하여 Private IP 전환 선행 조건 마련 |
| **Worker → External APIs** | DUR 등 외부 연동의 호출 경로와 인증 조건, VPC Egress 및 Cloud NAT 적용 조건 검토 |

**Related Engineering Documentation**

- [05. Cloud 인프라 및 관측성](../05-cloud-observability/README.md) — 배포 환경, 네트워크 구성, Metrics·Logs·Audit
- [06. 트러블슈팅](../06-troubleshooting/README.md) — VPC 통신 경로 분석 및 문제 해결 과정
- [07. 검증 및 코드 기여](../07-validation/README.md) — 통합·배포 점검 및 코드 증빙

### 02.6 Architecture Decisions & Source Documents — 설계 근거

<details>
<summary><strong>Architecture Decisions & Source Documents</strong></summary>

| Document | Engineering Focus |
| :--- | :--- |
| [ADR-001 · Django Modular Monolith](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/decisions/ADR-001-modular-monolith.md) | 도메인별 책임 분리 및 Backend 구조 |
| [ADR-003 · RabbitMQ / PostgreSQL responsibility](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/decisions/ADR-003-rabbitmq-without-redis.md) | 메시지 전달과 업무 상태 저장의 책임 분리 |
| [RabbitMQ & Celery Queue Layout](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/CELERY_RABBITMQ_QUEUES.md) | 작업 유형별 Queue·Worker·Beat 구성 |
| [AI Assistant & MCP Architecture](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/architecture/ai-assistant-and-mcp.md) | Assistant·MCP 요청 및 임상정보 조회 구조 |
| [ADR-004 · MCP through Django Internal API](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/decisions/ADR-004-mcp-through-backend-api.md) | Backend를 통한 임상정보 접근 경계 |
| [GCP Infrastructure](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/gcp) | 클라우드 환경 관련 구성 |
| [Cloud Run Inference Deployment](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/INFERENCE_CLOUD_RUN_DEPLOYMENT.md) | 추론 서비스 배포 및 연계 |
| [Observability Configuration](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/observability) | 운영 모니터링 및 로그 수집 설정 |

</details>

---

[← 01. 프로젝트 개요 및 개인 담당 범위](../01-overview/README.md) · [BrainOn 목차](../README.md) · [03. Backend 및 AI 서비스 통합 →](../03-backend-ai/README.md)
