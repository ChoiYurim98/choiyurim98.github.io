[← Portfolio Home](../README.md) · [Experience](./professional-experience.md) · [Technical Competencies](./technical-competencies.md) · [Projects & Contributions](./projects-contributions.md)

---

## <img src="../assets/icon-featured.png" alt="" width="22" height="22"> Featured Project

<img src="../assets/accent-line-beige.png" alt="" width="270" height="6">

# BrainOn — AI-assisted Clinical Decision Support System

**AI 기반 뇌혈관질환 임상의사결정지원시스템(CDSS)**

BrainOn은 임상정보·의료영상 AI 분석·의약품 안전성 검사·AI Assistant를 하나의 진료 흐름으로 연결한 3인 팀 프로젝트로, Django Backend를 중심으로 서비스 간 데이터 연계와 비동기 처리·접근권한·데이터 정합성·운영 추적을 함께 고려한 시스템 설계 및 구현

| 항목 | 내용 |
| :--- | :--- |
| **기간** | 2026.08 – 2026.10 · 약 8주 개발 |
| **팀 구성** | 3명 · Backend / Frontend / AI |
| **담당** | Backend 개발, Database 설계·연동, AI 서비스 통합, Cloud Infrastructure 구성·배포, Observability, E2E 검증 |
| **주요 기술** | Python · Django/DRF · PostgreSQL · RabbitMQ/Celery · FastAPI · MCP · GCP · Docker · Grafana · Prometheus · Loki · Alloy |
| **시연 영상** | [▶ BrainOn Project Demonstration](https://drive.google.com/file/d/1vU0C4fLHry9KaPiGLD3IHBEen3c5YxGn/preview) |
| **원본 저장소** | [brainCDSS/BrainCDSS — dev](https://github.com/brainCDSS/BrainCDSS/tree/dev) |
| **상세 기술 문서** | [BrainOn Engineering Portfolio](../projects/brainon/README.md) |

> **My Role — Backend to Operations**  
> 임상 API 구현부터 데이터베이스·비동기 작업·AI 서비스 연계, GCP 배포 및 운영 추적까지 담당 · 팀원 간 API 계약 조율, 서비스 통합 및 E2E 검증 수행

## 01. Project Overview — 무엇을 해결하려 했는가

뇌혈관질환 진료 과정에서 환자·진료·영상검사·AI 분석·처방 정보의 일관된 연결 필요성에 주목

서로 다른 기능에서 생성되는 데이터의 단절과 장시간 AI 분석·외부 API 오류가 진료 요청에 미치는 영향을 고려하여, 임상 Workflow 통합과 데이터 정합성·작업 분리·접근 제어·운영 추적을 중심으로 설계한 교육 팀 프로젝트

- **임상 데이터 연결:** 환자·Encounter·영상검사·AI 분석·처방 간 데이터 관계와 상태 검증
- **의료 AI 연계:** Backend의 분석 요청을 비동기 작업으로 전달하고 결과·실패 상태를 관리
- **처방 안전성:** DUR 기준정보를 저장·동기화하고 Medication Safety·CDS Hooks에 연결
- **운영 관점:** 인증·권한, Audit, 요청 단위 추적, 지표·로그 기반의 장애 조사 경로 구성

**관련 문서:** [01. Project Overview](../projects/brainon/01-overview/README.md)

## 02. System Architecture — 서비스 경계와 요청 흐름

**Logical Service Architecture** — Django Backend를 중심으로 임상 데이터, 비동기 작업, AI 서비스 및 운영 관측성의 책임을 분리한 논리적 서비스 흐름

```mermaid
flowchart TB
    UI["React Web / Flutter Apps"] --> ENTRY["HTTPS Entry / Routing"]
    ENTRY --> API["Django / DRF Backend"]
    API <--> PG[("PostgreSQL / Cloud SQL")]
    API --> MQ["RabbitMQ"]
    BEAT["Celery Beat / Scheduled Tasks"] --> MQ
    MQ --> WORKER["Celery Workers"]
    WORKER --> PG
    WORKER --> AI["FastAPI Inference Service"]
    WORKER --> DUR["MFDS DUR OpenAPI"]
    API --> AST["Assistant Service"]
    AST --> MCP["MCP Clinical Tools"]
    MCP -->|"Authenticated read-only API"| API
    AST --> GEMINI["Gemini / External AI"]
    API -.-> OBS["Metrics / Logs / Audit"]
    WORKER -.-> OBS
    OBS --> GRAF["Grafana / Prometheus / Loki"]
```

### 주요 설계 판단

| 설계 요소 | 적용한 이유 |
| :--- | :--- |
| **Django 중심의 Modular Monolith** | 임상 도메인별 API·Service 경계를 분리하면서 인증·권한·업무 상태를 일관되게 처리 |
| **RabbitMQ + Celery** | 추론·알림·기준정보 동기화 등 장시간 작업을 HTTP 요청 처리와 분리 |
| **PostgreSQL 중심의 상태 관리** | 임상 상태·작업 이력·Outbox 이벤트를 영속적으로 관리하고 참조 정합성 유지 |
| **Assistant / Inference 서비스 분리** | AI 기능은 독립 서비스로 실행하되 Backend의 인증된 경로·데이터 계약으로 연결 |
| **Observability / Audit 연결** | 요청·작업·오류를 같은 사건으로 추적할 수 있도록 식별자·로그·지표를 연결 |

설계 근거: [Django Modular Monolith ADR](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/decisions/ADR-001-modular-monolith.md) · [RabbitMQ / PostgreSQL ADR](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/decisions/ADR-003-rabbitmq-without-redis.md) · [MCP 접근 경계 ADR](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/decisions/ADR-004-mcp-through-backend-api.md)

**설계 상세:** [02. System Architecture & Engineering Decisions](../projects/brainon/02-architecture/README.md)

## 03. My Engineering Contributions — 실제 구현과 담당 범위

<table width="100%">
<tr>
<td width="50%" valign="top">
<strong>Cloud Infrastructure &amp; Observability</strong>
<p>GCP 서비스 구성·배포, VPC·DB·외부 API 통신 경로 점검, Grafana·Prometheus·Loki 모니터링 및 요청·오류 추적</p>
</td>
<td width="50%" valign="top">
<strong>Backend &amp; Data Integrity</strong>
<p>Django/DRF 임상 API, PostgreSQL 모델·연동, 권한·상태·버전·트랜잭션 관리</p>
</td>
</tr>
<tr>
<td valign="top">
<strong>Asynchronous Processing &amp; AI Integration</strong>
<p>RabbitMQ·Celery Worker/Beat, AI 추론·알림 작업, Assistant/MCP 서비스 연계</p>
</td>
<td valign="top">
<strong>Clinical Safety &amp; System Integration</strong>
<p>DUR·Medication Safety·CDS Hooks, Imaging·Surgical Planning, Frontend·Backend·AI API/E2E 검증</p>
</td>
</tr>
</table>

<details>
<summary><strong>전체 구현·담당 영역 8개 자세히 보기</strong></summary>

| Engineering Area | My Contribution |
| :--- | :--- |
| **Backend & Clinical Workflow** | Django/DRF REST API·비즈니스 로직, Imaging/DICOM·Surgical Planning, 임상 데이터 관계·상태·권한 검증 |
| **AI Assistant & MCP Integration** | Django Assistant Gateway·Internal MCP API, Assistant Service·MCP Tool 경로, 요청 Context·Scope·Trace 연계 |
| **Database & Data Integrity** | PostgreSQL 데이터 관계, 트랜잭션·행 잠금·Version 검증, 상태 전이·Audit 구조 |
| **Asynchronous Processing & Automation** | RabbitMQ/Celery Queue·Worker·Beat, Outbox·정기 작업·실패/재시도 경로 및 알림 연계 |
| **Clinical Safety & External Integration** | 식약처 DUR OpenAPI, 기준정보 Local DB 저장·동기화, Medication Safety·CDS Hooks 연계 |
| **Cloud Infrastructure & Deployment** | GCP VPC·Cloud Run·Cloud SQL·VM·Docker 환경 구성, 네트워크·DB·외부 API 연결 및 배포·점검 |
| **Observability & Traceability** | Grafana·Prometheus·Loki·Alloy, Dashboard, `request_id`·AuditLog·오류 Tracking Code |
| **System Integration & Quality** | Frontend·Backend·AI 간 API 계약, Git 병합·충돌 해결, 서비스 통합·E2E 검증과 트러블슈팅 |

</details>

### 03.1 Clinical Backend & Data Integrity

- **Imaging API:** 검사 처방·Study·History·Viewer Session API 및 Serializer·Permission·Selector·Service 계층 구성, 의료영상 검사와 Viewer Session 간 API 연계
- **Surgical Planning:** 계획·Clip·협업 메시지 API, 환자·진료·영상·AI 분석 참조 관계 검증, 확정·취소 상태 수정 제한 및 Version 기반 동시성 제어
- **정합성 관리:** `transaction.atomic()`·`select_for_update()`·Version 검증을 통한 다중 데이터 변경, 중복 생성 및 동시 수정 제어
- **API Routing:** 실제 구현 API가 Generated/Fallback API보다 우선 처리되도록 URL 등록 순서 정리

코드: [Imaging API](https://github.com/brainCDSS/BrainCDSS/tree/dev/backend/apps/imaging/api) · [Surgical Planning Service](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/surgical_planning/services/planning.py) · [직접 작성한 구현 Commit](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2)

**구현 상세:** [03. Backend & AI Integration](../projects/brainon/03-backend-ai/README.md) · [04. Database & Data Integrity](../projects/brainon/04-data-async/README.md)

### 03.2 Medication Safety & External DUR Integration

- **식약처 DUR 연동:** 외부 API 응답을 Local DB 기준정보로 저장하고 관리 Command·Service·Celery Task 기반 동기화 구성
- **검사 흐름:** Medication Master/성분 Mapping 기반 처방정보·DUR Rule 연결 및 CDS Hooks 경로의 Medication Safety 결과 제공
- **검사 규칙 지원:** DDI·DOSE·DUPLICATE·AGE·ELDERLY·PREGNANCY·DURATION·ALLERGY 검사 경로 구성
- **기준정보 수집·검증:** 병용금기(DDI)·용량주의(DOSE) OpenAPI 응답, Local DB 저장 및 규칙 활성화 확인

코드: [Medication Safety](https://github.com/brainCDSS/BrainCDSS/tree/dev/backend/apps/medication_safety) · [DUR 동기화 Task](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/medication_safety/tasks/dur_sync.py) · [PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35)

**구현 상세:** [03. Medication Safety & CDS Hooks](../projects/brainon/03-backend-ai/README.md)

### 03.3 Async Processing, AI Inference & Assistant/MCP

- **RabbitMQ/Celery:** AI 추론·알림·외부 연동 작업의 HTTP 요청 처리 분리, Worker·Beat 및 작업 유형별 Queue Routing 구성
- **작업 상태 관리:** AI 분석의 `QUEUED`·`PROCESSING`·`RETRYING`·`COMPLETED`·`FAILED` 상태, Attempt 이력, 실패 코드 및 결과 저장 경로 연계
- **Outbox / Scheduled Tasks:** 이벤트 발행·실패 재시도, 주기적 알림 및 DUR 기준정보 동기화 작업 연계
- **AI Assistant / MCP:** Django에서 인증된 사용자의 Actor·Role·Patient Scope 구성 및 Assistant/MCP 전달, 환자별 조회 Tool과 전체 업무 현황 Tool의 접근 범위 분리·검증
- **AI 서비스 통합:** FastAPI 기반 추론 서비스 요청·결과 처리, Cloud Run 추론 연계 및 FCM Web/Mobile 알림 변경사항의 팀 통합

코드: [Assistant Gateway](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/assistant/api/chat.py) · [MCP Registry](https://github.com/brainCDSS/BrainCDSS/blob/dev/mcp-server/src/tools/registry.py) · [AI/MCP 직접 작성 Commit](https://github.com/brainCDSS/BrainCDSS/commit/a5460a939bcd73243b0a35377b2ba46ecff86ee9) · [PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36)

**구현 상세:** [03. AI Assistant & Inference](../projects/brainon/03-backend-ai/README.md) · [04. Asynchronous Processing & Reliability](../projects/brainon/04-data-async/README.md)

### 03.4 Cloud Infrastructure, Deployment & Observability

- **배포·네트워크:** Cloud Run·Compute Engine VM·Cloud SQL(PostgreSQL)·Docker 환경 구성, Backend/Worker/DB/외부 서비스 연결 경로 및 VPC 접근 조건·DB Public/Private IP·외부 API Egress 점검
- **운영 모니터링:** Backend HTTP·Celery·RabbitMQ·DB·AI 분석 지표 및 Docker 로그 수집 경로 구성, Prometheus·Alloy·Loki·Grafana 연계, 7개 관리자 Dashboard 및 4개 유형의 Data Source 구성
- **요청 추적:** HTTP 요청의 `request_id` 부여·전달, AuditLog·비동기 작업·구조화 로그 연계 및 사용자용 `ERR-` Tracking Code와 내부 UUID의 역할 분리
- **부분 실패 감지:** HTTP `2xx` 응답에 포함된 `FAILED`·`TIMEOUT`·`DEGRADED`·`PARTIAL_FAILURE` 상태 분류 및 Metrics·Logs·Audit 연계
- **통합·배포 후 점검:** 서비스 설정·API 계약·실행 경로 대조, E2E 검증 및 배포 후 서비스 연계 점검

코드: [Grafana Dashboards](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/observability/grafana/dashboards) · [Operations Monitoring Commit](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6) · [Audit & Tracking Commit](https://github.com/brainCDSS/BrainCDSS/commit/4a9e70ece4b55258cab8541f555f3173bc829f53)

**구현 상세:** [05. Cloud Infrastructure & Observability](../projects/brainon/05-cloud-observability/README.md)

## 04. Engineering Challenges — 문제 분석 및 설계 개선

클라우드 통신·운영 추적·비동기 처리·임상 데이터 정합성·서비스 통합 과정의 기술적 문제 해결 및 설계 개선 사례

| Case | Engineering Challenge | 구분 | Engineering Outcome |
| :--- | :--- | :--- | :--- |
| [01](../projects/brainon/06-troubleshooting/README.md#case-01) | Cloud Infrastructure & VPC Connectivity | 구성·통신 검증 | HTTPS·Health HTTP 200, Broker 연결 로그, PSA 생성 |
| [02](../projects/brainon/06-troubleshooting/README.md#case-02) | Request Tracing & Error Tracking | 운영 추적 개선 | 오류 코드와 내부 요청·감사 기록 연결 |
| [03](../projects/brainon/06-troubleshooting/README.md#case-03) | Partial Failure Detection | 운영 관측성 개선 | HTTP 상태와 의존성 상태 분리 관측 |
| [04](../projects/brainon/06-troubleshooting/README.md#case-04) | Asynchronous Processing & Reliability | 안정성 설계 | 업무 상태 영속화 및 실패 이벤트 재처리 |
| [05](../projects/brainon/06-troubleshooting/README.md#case-05) | AI Assistant & MCP Access Control | 조회·권한 구조 개선 | 질문별 Context·접근 조건 분리 |
| [06](../projects/brainon/06-troubleshooting/README.md#case-06) | Data Integrity & Concurrency | 데이터 정합성 설계 | 참조 관계·업무 상태·동시 수정 제어 |
| [07](../projects/brainon/06-troubleshooting/README.md#case-07) | Git Integration & API Routing | 통합 문제 해결 | 병합 충돌 해결 및 실제 API 우선 Routing |

<details>
<summary><strong>Case 01 · Cloud Run·VM·Cloud SQL 통신 경로와 VPC 접근 구조</strong></summary>

**문제 상황** — 사용자 HTTPS 요청, Backend의 RabbitMQ 작업 전달, Cloud SQL 접근 및 외부 API 호출의 네트워크 경로가 서로 다른 구성

| 점검 대상 | 당시 설정 |
| :--- | :--- |
| Backend Cloud Run | `default` VPC · Direct VPC Egress · `private-ranges-only` |
| RabbitMQ VM | `default` VPC · 사설 IP |
| 기존 Cloud SQL (`brainon-cdss`) | Public IP 연결 구성 |
| 별도 `brainon-vpc` | 초기 Private Service Access(PSA) 구성 전 |

**원인 분석**

- Cloud Run Ingress(진입)와 Egress(송신)의 역할 및 접근 조건 차이
- `private-ranges-only`의 사설 IP 대상 VPC 경유와 공개 IP 대상 DB·외부 API 경로의 차이
- `default` VPC와 `brainon-vpc`의 네트워크 분리 및 Cloud SQL 사설 연결을 위한 VPC 일치·접근 조건 확인 필요

**조치**

- HTTPS Load Balancer의 Serverless NEG·URL Map 구성으로 `/`는 Frontend, `/api/*`는 Django Backend에 전달
- Backend·VM·RabbitMQ/Celery 연결 대상·포트·인증 설정 점검 및 Worker의 Broker 연결 로그 확인
- `brainon-vpc`의 Private Service Access 연결 생성으로 Cloud SQL Private IP 구성의 선행 조건 마련
- DB 접속과 외부 API 호출의 네트워크 경로 분리 점검 및 Cloud NAT 적용 조건 검토

**검증 결과** — 커스텀 도메인 서비스 화면 및 `/api/v1/health/` HTTP `200`, Celery Worker의 RabbitMQ 연결 로그, PSA 연결 생성 확인

**Engineering Outcome** — HTTPS 진입점 구성, Worker의 Broker 연결 검증 및 DB 사설 연결 준비

**관련 코드·설정** — [GCP Infra](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/gcp) · [Cloud Run Inference Guide](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/INFERENCE_CLOUD_RUN_DEPLOYMENT.md) · [PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36)

**상세 사례:** [Case 01 · Cloud Infrastructure & VPC Connectivity](../projects/brainon/06-troubleshooting/README.md#case-01)

</details>

<details>
<summary><strong>Case 02 · 사용자 오류 코드와 내부 요청 추적 연결</strong></summary>

**문제 상황** — 내부 요청 UUID의 낮은 사용자 가독성 및 오류 문의와 내부 요청·감사 기록의 연계 필요

**원인 분석** — 사용자용 식별자와 운영 추적 식별자의 역할 차이, 오류 응답·Middleware·Audit 조회 간 일관된 추적 경로 필요

**조치** — 내부 `request_id`를 기준 식별자로 유지하고 사용자용 `ERR-` Tracking Code를 오류 응답에 연계, Middleware·Audit 조회·관리자 화면 연결

**구현 결과** — 사용자 오류 코드에서 내부 요청 및 감사 정보를 조사할 수 있는 코드 경로 구성

**근거** — [Audit / Error Tracking Commit](https://github.com/brainCDSS/BrainCDSS/commit/4a9e70ece4b55258cab8541f555f3173bc829f53)

**상세 사례:** [Case 02 · Request Tracing & Error Tracking](../projects/brainon/06-troubleshooting/README.md#case-02)

</details>

<details>
<summary><strong>Case 03 · HTTP 성공 응답 내부의 부분 실패 감지</strong></summary>

**설계 과제** — HTTP 요청 성공 시에도 내부 의존 서비스의 실패·지연이 응답에 포함될 수 있어 HTTP 상태와 실제 업무 처리 상태의 분리 관측 필요

**조치** — HTTP `2xx` 응답의 `FAILED`·`TIMEOUT`·`DEGRADED`·`PARTIAL_FAILURE`를 별도 운영 신호로 분류하고 Prometheus Counter·구조화 Warning Log·`DEPENDENCY_DEGRADED` Audit 이벤트 연계

**구현 결과** — HTTP 수준의 성공과 업무·의존 서비스 수준의 실패를 독립적으로 확인할 수 있는 관측성 로직 구성

**근거** — [Monitoring / Error Tracing Commit](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6) · [Observability Configuration](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/observability)

**상세 사례:** [Case 03 · Partial Failure Detection](../projects/brainon/06-troubleshooting/README.md#case-03)

</details>

<details>
<summary><strong>Case 04 · 비동기 작업 분리와 처리 상태 관리</strong></summary>

**설계 과제** — 실행 시간과 실패 조건이 다른 의료영상 AI 분석·알림·외부 기준정보 동기화의 HTTP 요청 처리 분리 및 실패 이후 업무 상태 관리 필요

**조치** — RabbitMQ·Celery Worker/Beat 및 작업 유형별 Queue Routing 구성, AI 분석 상태(`QUEUED`·`PROCESSING`·`RETRYING`·`COMPLETED`·`FAILED`)·Attempt 이력·실패 코드·결과 저장 연계, Outbox 발행·재시도 및 정기 작업 구조 구성

**구현 결과** — 요청 처리와 비동기 실행의 책임 분리, PostgreSQL 기반 작업 진행·실패 상태 관리 및 이벤트 재처리 경로 구성

**근거** — [Queue Layout](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/CELERY_RABBITMQ_QUEUES.md) · [DUR Sync Task](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/medication_safety/tasks/dur_sync.py) · [PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36)

**상세 사례:** [Case 04 · Asynchronous Processing & Reliability](../projects/brainon/06-troubleshooting/README.md#case-04)

</details>

<details>
<summary><strong>Case 05 · MCP의 환자별 Context와 전체 업무 조회 분리</strong></summary>

**문제 상황** — 초기 Assistant 흐름의 환자 Context 전제로 일반 질문과 전체 업무 현황 조회에도 환자 선택 필요

**원인 분석** — 환자별 임상정보 조회와 환자 선택이 필요하지 않은 업무 조회의 입력 조건 및 접근 범위 분리 필요

**조치** — 질문 유형별 Tool Routing 분리, 환자별 조회의 Patient Scope 및 전체 업무 조회의 Role 검증 적용, Django에서 Actor·Role·Patient Scope 구성 및 인증된 Django Internal API 기반 임상정보 조회

**구현 결과** — 환자별 조회와 환자 미선택 조회의 입력·권한 조건 분리 및 관련 테스트 코드 추가

**근거** — [MCP Context & Routing Commit](https://github.com/brainCDSS/BrainCDSS/commit/a5460a939bcd73243b0a35377b2ba46ecff86ee9) · [MCP 접근 경계 ADR](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/decisions/ADR-004-mcp-through-backend-api.md)

**상세 사례:** [Case 05 · AI Assistant & MCP Access Control](../projects/brainon/06-troubleshooting/README.md#case-05)

</details>

<details>
<summary><strong>Case 06 · Surgical Planning 데이터 정합성과 동시 수정 제어</strong></summary>

**설계 과제** — 환자·진료·영상·AI 분석 결과를 참조하는 수술계획의 상태 변경과 동시 수정 시 참조 불일치 및 변경 충돌 제어 필요

**조치** — 참조 관계와 변경 가능 상태 검증, `transaction.atomic()`·`select_for_update()`·Version 검증 적용 및 확정·취소 상태 수정 제한

**구현 결과** — 다중 데이터 변경의 트랜잭션 경계, 행 잠금과 버전 검증을 통한 동시 수정 제어 및 Version 불일치 시 `409 Conflict` 처리

**근거** — [Surgical Planning Service](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/surgical_planning/services/planning.py) · [구현 Commit](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2)

**상세 사례:** [Case 06 · Data Integrity & Concurrency](../projects/brainon/06-troubleshooting/README.md#case-06)

</details>

<details>
<summary><strong>Case 07 · Surgical Planning 병합 충돌과 API Routing</strong></summary>

**문제 상황** — `dev` 변경사항 통합 과정에서 Surgical Planning의 Permission·Serializer·View·Service 및 `config/urls.py` 충돌 발생, Generated/Fallback API와 실제 구현 API 우선순위 점검 필요

**원인 분석** — 병렬 개발에 따른 동일 도메인 파일·URL 등록 구조 변경 중첩 및 실제 구현 경로 우선 호출 조건 확인 필요

**조치** — 변경 파일별 차이 비교 및 검증된 Backend 구현 기준 병합, 실제 구현 API 우선 URL 등록 순서 정리, Django Check·Migration 검사 및 관련 회귀 테스트 수행

**검증 결과** — Surgical Planning 충돌 해결 및 PR #35 `dev` 병합 완료 · Django Check·Migration 검사 정상 · Medication Safety 회귀 테스트 **15개 PASS** 및 MEDM E2E 검증

**근거** — [PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) · [Surgical Planning Commit](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2)

**상세 사례:** [Case 07 · Git Integration & API Routing](../projects/brainon/06-troubleshooting/README.md#case-07)

</details>

## 05. Validation & Results — 검증 기록

PR 통합 검증 및 클라우드 실행 환경 점검 기록

| 검증 항목 | 확인된 결과·범위 | 근거 |
| :--- | :--- | :--- |
| **Backend 기본 검증** | `python manage.py check`, Migration 누락 검사 정상 | [PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) |
| **Medication Safety** | 관련 Regression Test **15개 PASS** | [PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) |
| **DUR / E2E** | 기준정보 응답·DB 저장·규칙 활성화, MEDM → Safety 연계 확인 | [PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) |
| **투여기간 경계 검사** | 허용 기간 정상 / 초과 시 `DURATION / MAJOR` Alert 확인 | [PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) |
| **Assistant / Inference 통합** | Django Check, Frontend Test·Build, Compose Config 검사 기록 | [PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36) |
| **배포·서비스 연계** | Cloud 환경 구성·배포·서비스 간 API/E2E 흐름 점검 수행 | [원본 저장소](https://github.com/brainCDSS/BrainCDSS/tree/dev) |
| **HTTPS / Backend Health** | 커스텀 도메인 및 `/api/v1/health/` HTTP `200` | [Case 01](../projects/brainon/06-troubleshooting/README.md#case-01) |
| **RabbitMQ / Celery** | Worker의 Broker 연결 로그 확인 | [Cloud & Connectivity](../projects/brainon/05-cloud-observability/README.md) |
| **Database Networking** | `brainon-vpc` Private Service Access 연결 생성 | [Case 01](../projects/brainon/06-troubleshooting/README.md#case-01) |
| **Grafana Access** | Grafana·Gateway 실행 및 비인증 요청 HTTP `401` | [Operational Access](../projects/brainon/05-cloud-observability/README.md) |
| **Observability Configuration** | 관리자 Dashboard JSON 7개 및 Data Source 4개 유형 구성 | [Grafana Dashboards](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/observability/grafana/dashboards) |

**검증 상세:** [07. Validation, Results & Code Contributions](../projects/brainon/07-validation/README.md)

## 06. Selected Code Contributions — 구현 및 통합 증빙

개인 직접 구현 Commit 4개 및 팀 통합 Pull Request 2개

| 코드 증빙 | 해당 PR·커밋에서 확인할 수 있는 내용 |
| :--- | :--- |
| [PR #35 — Clinical Backend · DUR](https://github.com/brainCDSS/BrainCDSS/pull/35) | DUR·Medication Safety·CDS Hooks·Imaging·Surgical Planning 기능 통합, 라우팅·병합 충돌 해결 및 관련 회귀 테스트 15건 기록 |
| [PR #36 — Assistant · MCP · Inference](https://github.com/brainCDSS/BrainCDSS/pull/36) | Assistant/MCP·FCM·Cloud Run 추론 연계, Django Check·Frontend Test/Build·Compose Config 검증 |
| [Imaging · Surgical Planning Commit](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2) | Imaging Order·Study·History·Viewer API 및 Planning의 Serializer·Permission·Service 구현 |
| [Assistant · MCP Commit](https://github.com/brainCDSS/BrainCDSS/commit/a5460a939bcd73243b0a35377b2ba46ecff86ee9) | Django Assistant API, Assistant Service, MCP Context·Tool Routing 구현 및 테스트 |
| [Monitoring · Error Tracing Commit](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6) | Grafana 운영 대시보드 JSON, Celery Metrics, 사용자 오류 표시 및 운영 추적 화면 연계 |
| [Audit · Request Tracking Commit](https://github.com/brainCDSS/BrainCDSS/commit/4a9e70ece4b55258cab8541f555f3173bc829f53) | Audit 조회·접근 처리, Middleware·오류 응답과 관리자 감사 화면 연계 |

**기여 및 검증 상세:** [07. Personal Commit & Pull Request Validation](../projects/brainon/07-validation/README.md)

## 07. Architecture, Monitoring & Technical Documentation

전체 서비스 흐름, 대시보드 설정, 설계 문서 및 검증 기록을 확인할 수 있는 기술 자료

<!-- 실제 시연 영상 URL / 서비스·Grafana 화면 -->

### Project Demonstration

<p align="center">
  <a href="https://drive.google.com/file/d/1vU0C4fLHry9KaPiGLD3IHBEen3c5YxGn/preview">
    <img src="../assets/brainon-thumbnail.png"
         alt="BrainOn Project Demonstration"
         width="850">
  </a>
</p>

<p align="center">
  <a href="https://drive.google.com/file/d/1vU0C4fLHry9KaPiGLD3IHBEen3c5YxGn/preview">
    <strong>▶ BrainOn 프로젝트 시연 영상 보기</strong>
  </a>
</p>

<p align="center">
  의료진 Web·Mobile 및 HoDoc 환자용 App의 주요 서비스 시연
</p>

| 확인 자료 | 내용 |
| :--- | :--- |
| **System Architecture** | [전체 시스템 아키텍처](../projects/brainon/02-architecture/README.md) — React/Flutter → Django → PostgreSQL·RabbitMQ/Celery·AI·Assistant 서비스 연결 구조 |
| **Grafana · API & Async** | [API 대시보드 설정](https://github.com/brainCDSS/BrainCDSS/blob/dev/infra/observability/grafana/dashboards/brainon-admin-api.json) · [비동기 작업 대시보드 설정](https://github.com/brainCDSS/BrainCDSS/blob/dev/infra/observability/grafana/dashboards/brainon-admin-async.json) |
| **Grafana · Audit & Infrastructure** | [요청·감사 추적 대시보드 설정](https://github.com/brainCDSS/BrainCDSS/blob/dev/infra/observability/grafana/dashboards/brainon-admin-audit-trace.json) · [인프라 대시보드 설정](https://github.com/brainCDSS/BrainCDSS/blob/dev/infra/observability/grafana/dashboards/brainon-admin-infrastructure.json) |
| **Integration / Tests** | [PR #35 — 의료정보·처방안전·검사 API](https://github.com/brainCDSS/BrainCDSS/pull/35) · [PR #36 — Assistant·추론·알림 연계](https://github.com/brainCDSS/BrainCDSS/pull/36) |

추가 설계·구현 문서: [Architecture Decisions](https://github.com/brainCDSS/BrainCDSS/tree/dev/docs/decisions) · [RabbitMQ/Celery Queue Layout](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/CELERY_RABBITMQ_QUEUES.md) · [MCP Architecture](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/architecture/ai-assistant-and-mcp.md) · [Observability Configuration](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/observability)

### BrainOn Engineering Documentation

| Document | Engineering Scope |
| :--- | :--- |
| **[00. BrainOn Overview](../projects/brainon/README.md)** | 프로젝트 기술 포트폴리오 메인 |
| **[01. Project Overview](../projects/brainon/01-overview/README.md)** | 프로젝트 배경·임상 Workflow·개인 담당 범위 |
| **[02. System Architecture](../projects/brainon/02-architecture/README.md)** | 서비스 경계·설계 판단·배포 구조 |
| **[03. Backend & AI Integration](../projects/brainon/03-backend-ai/README.md)** | 임상 API·MCP·AI 추론·DUR |
| **[04. Data & Async Reliability](../projects/brainon/04-data-async/README.md)** | 정합성·Transaction·Queue·Outbox·Retry |
| **[05. Cloud & Observability](../projects/brainon/05-cloud-observability/README.md)** | GCP·VPC·배포·Metrics·Logs·Audit |
| **[06. Troubleshooting](../projects/brainon/06-troubleshooting/README.md)** | 기술적 문제 해결 및 설계 개선 7개 사례 |
| **[07. Validation & Contributions](../projects/brainon/07-validation/README.md)** | PR·Commit·테스트·배포 및 운영 검증 |

---

[← 메인 포트폴리오로 돌아가기](../README.md) · [BrainOn 상세 기술 포트폴리오](../projects/brainon/README.md) · [원본 팀 저장소](https://github.com/brainCDSS/BrainCDSS/tree/dev)
