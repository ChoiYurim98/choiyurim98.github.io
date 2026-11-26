[← BrainOn Overview](../README.md) · [Portfolio Home](../../../README.md) · [Original Team Repository](https://github.com/brainCDSS/BrainCDSS/tree/dev)

## 01. Project Overview & My Role

**BrainOn**은 뇌혈관질환 환자의 임상정보, 의료영상 AI 분석, 의약품 안전성 검증 및 AI Assistant를 하나의 진료 Workflow로 연결하는 임상의사결정지원시스템(CDSS)입니다.

개별 기능을 구현하는 데 그치지 않고, 환자·진료·영상·처방 데이터와 AI 분석 결과를 연계하여 의료진이 진료 과정에서 필요한 정보를 확인할 수 있는 서비스 구조를 구현하는 것을 목표로 했습니다.

| Project Information | Details |
| :--- | :--- |
| **Project Type** | AI 기반 의료 소프트웨어 개발 · 교육 과정 최종 팀 프로젝트 |
| **Development Period** | 2026.08 – 2026.10 (약 8주) |
| **Team** | 3인 · Backend / Frontend / AI |
| **My Role** | Backend Engineering · Database · AI Service Integration · Cloud Infrastructure · Observability · E2E Validation |

### 01.1 Project Background — 개발 배경

뇌혈관질환 진료 과정에서는 환자의 임상정보, 의료영상, AI 분석 결과, 처방정보 등 다양한 데이터가 활용됩니다. 이러한 정보를 일관된 진료 흐름에서 활용하기 위해서는 데이터 간 연계뿐 아니라 업무 상태, 접근권한 및 서비스 안정성을 함께 고려해야 합니다.

BrainOn은 임상정보와 의료영상 AI 분석, 처방 안전성 검사, AI Assistant를 하나의 진료 Workflow로 연결하고, 의료진의 정보 조회와 임상 의사결정을 지원하는 통합 서비스 구현을 목표로 개발했습니다.

병원 IT 시스템 운영 경험을 설계에 반영하여 장시간 작업의 비동기 처리, 서비스 간 책임 분리, 데이터 정합성, 접근 통제 및 운영 추적 체계를 함께 구성했습니다.

### 01.2 Engineering Objectives — 해결하고자 한 기술적 과제

| Engineering Challenge | Design Direction |
| :--- | :--- |
| **Clinical Data Integration** | 환자·Encounter·영상검사·AI 분석·처방 간 참조 관계와 업무 상태를 연결하고 일관성 유지 |
| **Long-running Workloads** | 의료영상 AI 추론, 기준정보 동기화, 알림 등 장시간 작업을 HTTP 요청 처리에서 분리 |
| **Clinical Safety** | DUR 기준정보와 처방 데이터를 연계하여 의약품 안전성 검사 및 의료진의 판단 지원 |
| **Controlled Data Access** | 인증·역할·환자 접근 범위를 기반으로 임상정보 조회 경계를 구성 |
| **Service Connectivity** | Backend·DB·Worker·AI 서비스 및 외부 API 간 통신 조건을 구분하고 배포·통합 과정에서 점검 |
| **Operational Traceability** | 요청 식별자·업무 상태·감사 기록·지표·로그를 연결하여 오류 조사 및 운영 점검 지원 |

**Related Engineering Documentation**

- [02. 시스템 아키텍처](../02-architecture/README.md) — 서비스 구조 및 설계 의사결정
- [03. Backend 및 AI 서비스 통합](../03-backend-ai/README.md) — 임상 API 및 AI 서비스 구현
- [04. 데이터 정합성 및 비동기 처리](../04-data-async/README.md) — 데이터 관리 및 작업 처리 안정성
- [05. Cloud 인프라 및 관측성](../05-cloud-observability/README.md) — 서비스 배포 및 운영 추적

### 01.3 Service Scope — 주요 사용자 및 서비스 범위

| User Group | Service Scope |
| :--- | :--- |
| **환자** | HoDoc 모바일 앱 기반 예약·복약정보 및 알림 확인 |
| **신경과·신경외과 의료진** | 환자·진료정보 조회, 의료영상 AI 분석, 수술계획, 처방 안전성 검사 및 AI Assistant 활용 |
| **영상의학과 판독의** | 영상검사 정보 및 AI 분석 결과 확인 |
| **간호사·원무·의무기록 담당자** | 역할 기반 환자정보 및 진료 관련 업무 관리 |
| **시스템·AI 관리자** | 시스템 상태, AI 작업 현황, 운영 지표, 오류 및 감사 기록 관리 |

### 01.4 Clinical Workflow — 전체 임상 업무 흐름

```mermaid
flowchart TD
    H["HoDoc 환자용 모바일 앱"]
    H --> N["예약 · 복약정보 · 알림 확인"]

    P["환자 등록 및 진료 접수"] --> E["환자 · Encounter 정보"]

    E --> I["영상검사 및 의료영상 정보"]
    I --> A["AI 분석 요청 · 비동기 처리"]
    A --> R["영상 AI 결과 확인"]
    A -.-> F["작업 상태 · 재시도 · 실패 관리"]
    R --> S["수술계획 · 임상 판단 지원"]

    E --> RX["처방정보"]
    RX --> DUR["Medication Safety 검사"]
    DB[("DUR 기준정보 Local DB")] --> DUR
    DUR --> C["안전성 검사 결과 · Alert 확인"]

    Q["AI Assistant 요청"] --> T{"질문 유형 확인"}
    T -->|"일반 질문"| G["Gemini 응답"]
    T -->|"임상정보 및 업무 현황 조회"| M["MCP Tool · 접근 범위 검증"]
    M --> G

    R --> V["의료진의 결과 검토 및 임상 판단"]
    S --> V
    C --> V
    G --> V

    E -.-> O["접근권한 · Audit · 운영 추적"]
    A -.-> O
    RX -.-> O
    Q -.-> O
```

> 서비스 호출 경로와 배포 구조 확인: [02. 시스템 아키텍처](../02-architecture/README.md) 및 [05. Cloud 인프라 및 관측성](../05-cloud-observability/README.md)

---

### 01.5 What I Owned — 개인 담당 업무

> **My Role**  
> Backend 개발과 클라우드 인프라 구성, 서비스 배포 및 통합·E2E 검증 담당
> 기능을 구현하는 과정에서 데이터의 일관성, 서비스 간 연결, 실패 처리 및 운영 추적을 함께 고려하며 개발에서 운영까지 이어지는 시스템 관점을 적용

| Responsibility | My Contributions |
| :--- | :--- |
| **Backend & Clinical Workflow** | Django/DRF 기반 REST API·비즈니스 로직, Imaging/DICOM·Surgical Planning 기능 및 데이터 관계 검증, JWT/RBAC 공동 구현 |
| **Database & Data Integrity** | PostgreSQL 데이터 모델·관계 설계 및 연동, 상태 전이·트랜잭션·행 잠금·Version 기반 동시성 및 정합성 관리 |
| **Medication Safety** | 식약처 DUR OpenAPI 연동, 기준정보 Local DB 저장·동기화, Medication Safety 검사 및 CDS Hooks 연계 |
| **AI Assistant & MCP** | Django Assistant Gateway·Internal API, MCP Clinical Tool 연계, Actor·Role·Patient Scope 및 Vertex AI Gemini 연계 경로 구성 |
| **AI Inference & Notifications** | FastAPI Inference 요청·결과 연계, Celery 작업 상태 및 결과 저장 흐름, FCM Web/Mobile 알림 변경사항 통합 |
| **Async Processing** | RabbitMQ/Celery Queue·Worker·Beat, 작업 유형별 Routing, Outbox 발행·정기 작업 및 재시도·실패 처리 경로 구성 |
| **Cloud Infrastructure & Deployment** | GCP VPC·Cloud Run·Cloud SQL·Compute Engine VM·Docker 환경 구성·배포, 서비스 간 통신 경로 및 접근 조건 점검 |
| **Observability & Traceability** | Grafana·Prometheus·Loki·Alloy, 운영 대시보드, Metrics·Logs, `request_id`·AuditLog·사용자 오류 Tracking Code 및 부분 실패 관측 |
| **System Integration & E2E Validation** | FE·AI 담당자와 API 계약 조율, 서비스 연계·통합 테스트·E2E 검증, 배포 후 점검·Git 병합 및 트러블슈팅 수행 |

### 01.6 Engineering Collaboration & System Integration

Backend·Frontend·AI 담당자 간 API 계약과 데이터 흐름을 조율하고, 개별 개발 결과가 하나의 임상 Workflow로 연결될 수 있도록 서비스 통합 및 E2E 검증을 수행했습니다.

| Collaboration Area | My Contributions |
| :--- | :--- |
| **API Contract & Data Flow** | Frontend·AI 담당자와 API 요청·응답 구조, 데이터 관계 및 서비스 간 연계 조건 조율 |
| **Authentication & Authorization** | JWT/RBAC 공동 구현, 역할별 API 접근 및 임상정보 조회 조건 연계 |
| **Cross-service Integration** | Django Backend와 AI Inference·Assistant/MCP·FCM 알림 서비스 간 연계 및 통합 검증 |
| **Git & Code Integration** | 병렬 개발에 따른 브랜치 병합, 코드 충돌 해결, API Routing 및 변경사항 정합성 검토 |
| **Deployment & E2E Validation** | 클라우드 환경 배포, 서비스 간 연결 및 전체 업무 흐름 검증, 배포 후 오류 분석 및 점검 |

> 통합 과정의 문제 해결 사례: [06. 트러블슈팅](../06-troubleshooting/README.md)

### 01.7 Implementation Evidence — 담당 업무 확인 자료

| Area | Evidence |
| :--- | :--- |
| **Clinical Backend & Medication Safety** | [PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) · [Imaging / Surgical Planning Commit](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2) |
| **AI Integration & MCP** | [PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36) · [Assistant / MCP Commit](https://github.com/brainCDSS/BrainCDSS/commit/a5460a939bcd73243b0a35377b2ba46ecff86ee9) |
| **Cloud & Observability** | [Cloud / Observability 상세 문서](../05-cloud-observability/README.md) · [Monitoring Commit](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6) |
| **Audit & Request Tracking** | [Audit / Tracking Commit](https://github.com/brainCDSS/BrainCDSS/commit/4a9e70ece4b55258cab8541f555f3173bc829f53) |

> 개인 구현 Commit / 팀 통합 PR 상세 범위 및 검증 결과 확인: [07. 검증 및 코드 기여](../07-validation/README.md)

---

[BrainOn 목차](../README.md) · [02. 시스템 아키텍처 →](../02-architecture/README.md)
