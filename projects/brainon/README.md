<p align="center">
  <a href="../../README.md">Portfolio Home</a> ·
  <a href="../../sections/featured-project.md">Featured Project</a> ·
  <a href="https://github.com/brainCDSS/BrainCDSS/tree/dev">Original Team Repository</a>
</p>

<p align="center">
  <img src="../../assets/hero-gradient.png" alt="BrainOn portfolio header" width="100%" />
</p>

<h1 align="center">BrainOn</h1>

<p align="center"><strong>Backend Engineering · Cloud Infrastructure · AI Service Integration · Operations</strong></p>

<p align="center">AI 기반 뇌혈관질환 임상의사결정지원시스템(CDSS) · 3인 팀 프로젝트 · 2026.08–10 (8주)</p>

---

> **Engineering Perspective**  
> 임상 업무와 AI 기능을 하나의 서비스로 연결하면서, 데이터 정합성·비동기 처리·접근 통제·운영 관측성을 함께 고려했습니다.  
> Backend 기능 구현에 그치지 않고 서비스 간 연결, Cloud Infrastructure 구성·배포, 통합 검증 및 장애 추적까지 이어지는 시스템 관점을 중심으로 기여했습니다.

## Project at a Glance

BrainOn은 임상정보, 의료영상 AI 분석, DUR 기반 의약품 안전성 검증, AI Assistant를 하나의 진료 Workflow로 연결하는 프로젝트입니다.

분리된 임상 데이터와 AI 기능을 일관된 서비스 흐름으로 연결하고, 장시간 분석 작업과 외부 API 연동을 HTTP 요청 처리에서 분리하여 데이터 정합성·서비스 안정성·운영 추적을 함께 고려하는 것을 목표로 했습니다.

**Clinical Workflow:** 환자·진료정보 → 영상검사 및 AI 분석 → 임상정보 조회·처방 안전성 검사 → 결과 확인 및 의사결정 지원

| Focus | My Work |
| :--- | :--- |
| **Backend & Data** | Django/DRF 임상 API, Imaging·Surgical Planning, PostgreSQL 데이터 모델·정합성, DUR·Medication Safety·CDS Hooks |
| **AI & Asynchronous Integration** | Assistant·MCP·Inference 연계, RabbitMQ/Celery Worker·Beat, Outbox·작업 상태·재시도·FCM 알림 |
| **Cloud & Operations** | GCP VPC·Cloud Run·Compute Engine·Cloud SQL 환경 구성, Docker 기반 배포, 서비스 간 통신 경로 점검 및 통합·E2E 검증 |
| **Observability** | Grafana·Prometheus·Loki·Alloy, 운영 대시보드, AuditLog·`request_id`·사용자 오류 Tracking Code 및 부분 실패 관측 |

> **My Role**  
> 3인 팀 프로젝트(Backend · Frontend · AI)에서 Backend 개발과 데이터베이스 설계·연동, 클라우드 인프라 구성·배포, 운영 추적 및 통합·E2E 검증을 담당했습니다. JWT/RBAC는 공동 구현 범위이며, AI 모델 자체의 개발보다는 추론 서비스와 임상 Workflow의 Backend 연계 및 팀 통합을 담당했습니다.

---

## Project Results

| Area | Implementation & Validation |
| :--- | :--- |
| **Clinical Backend & Medication Safety** | 임상 API·DUR 기준정보 저장 및 처방 안전성 검사 연계, 관련 회귀 테스트 **15건 PASS** 및 MEDM → Medication Safety E2E 검증 기록 ([PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35)) |
| **AI & Service Integration** | Assistant·MCP·Cloud Run 추론 서비스 및 FCM 연계, Django Check·Frontend Test/Build·Compose Config 검증 기록 ([PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36)) |
| **Cloud Infrastructure** | HTTPS 진입점 응답, Celery의 RabbitMQ 연결 및 Private Service Access 생성 확인. 배포 단계별 통신 검증 범위는 [05. Cloud 인프라](./05-cloud-observability/README.md)와 [06. 트러블슈팅](./06-troubleshooting/README.md) 참조 |
| **Observability & Traceability** | Grafana 대시보드·Celery Metrics·오류 코드·Audit 조회를 연결하고, HTTP 성공 응답 내부의 의존성 실패를 별도 운영 신호로 분류하는 코드 구조 구현 |

검증 결과는 프로젝트 개발·통합 당시의 기록이며, 현재 서비스 가용성이나 전체 사설망 전환 및 모든 외부 연동의 정상 동작을 보장하는 의미는 아닙니다.

**[검증 상세 기록 및 코드 기여 →](./07-validation/README.md)**

<!-- 실제 시연 영상의 공유 URL 및 서비스 화면 경로가 확인되면 여기에 추가 -->

---

## Explore the Project

관심 있는 항목을 클릭하면 **별도의 README 페이지로 이동**합니다. 각 페이지에서 핵심 설계 판단, 상세 구현, 트러블슈팅 및 코드 증빙을 확인할 수 있습니다.

| Section | What You'll Find |
| :--- | :--- |
| **[01. 프로젝트 개요 및 개인 담당 범위](./01-overview/README.md)** | 개발 배경·목표·서비스 범위·임상 Workflow·개인 및 공동 구현 범위 |
| **[02. 시스템 아키텍처](./02-architecture/README.md)** | Django 중심 서비스 구조·책임 분리·데이터 흐름·설계 의사결정 및 ADR |
| **[03. Backend 및 AI 서비스 통합](./03-backend-ai/README.md)** | 임상 API·Imaging·Surgical Planning·Assistant/MCP·AI 추론·DUR/CDS Hooks 구현 |
| **[04. 데이터 정합성 및 비동기 처리](./04-data-async/README.md)** | PostgreSQL·Transaction·Row Lock·Version·RabbitMQ/Celery·Outbox·상태 및 재시도 관리 |
| **[05. Cloud 인프라 및 관측성](./05-cloud-observability/README.md)** | GCP·VPC·Cloud SQL·서비스 배포·네트워크 경로·Grafana·Metrics·Logs·Audit |
| **[06. 트러블슈팅](./06-troubleshooting/README.md)** | VPC·오류 추적·부분 실패·비동기 안정성·MCP 접근 제어·데이터 정합성·Git/API Routing 문제 분석 |
| **[07. 검증 및 코드 기여](./07-validation/README.md)** | PR #35/#36·통합 및 회귀 테스트·직접 작성 Commit·검증 범위 및 결과 |

---

## Implementation Evidence

개인 구현 Commit과 팀 변경사항을 포함한 통합 PR을 구분하여 정리했습니다.

| Evidence | Source |
| :--- | :--- |
| **Clinical Backend / DUR / Imaging Integration** | [Merged PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) |
| **Assistant / MCP / Inference Integration** | [Merged PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36) |
| **Imaging & Surgical Planning** | [Implementation Commit](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2) |
| **Assistant & MCP Context / Access Control** | [Implementation Commit](https://github.com/brainCDSS/BrainCDSS/commit/a5460a939bcd73243b0a35377b2ba46ecff86ee9) |
| **Operations Monitoring & Grafana** | [Implementation Commit](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6) |
| **Request Tracking & Audit** | [Implementation Commit](https://github.com/brainCDSS/BrainCDSS/commit/4a9e70ece4b55258cab8541f555f3173bc829f53) |

---

<p align="center">
  <a href="../../README.md">← Back to Main Portfolio</a> ·
  <a href="../../sections/featured-project.md">Featured Project</a> ·
  <a href="./01-overview/README.md">01. Project Overview →</a>
</p>
