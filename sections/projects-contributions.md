[← Portfolio Home](../README.md) · [Featured Project](./featured-project.md) · [Experience](./professional-experience.md) · [Technical Competencies](./technical-competencies.md) · [Projects & Contributions](./projects-contributions.md)

---

## <img src="../assets/icon-projects.png" alt="" width="22" height="22"> Projects & Contributions

<img src="../assets/accent-line-beige.png" alt="" width="270" height="6">

### BrainOn CDSS

**AI 기반 뇌혈관질환 임상의사결정지원시스템** | **2026.08 – 2026.10** | **3인 팀 프로젝트**

**Repository:** [brainCDSS/BrainCDSS (`dev`)](https://github.com/brainCDSS/BrainCDSS/tree/dev)

진료 Workflow에 의료영상 AI 분석, 의약품 안전성 검사, AI Assistant를 연결한 프로젝트 — Django 기반 Backend·데이터 연동 구현부터 Cloud 환경 구성·배포 및 서비스 통합 검증까지 수행

**My Responsibilities:** Backend 개발 · Database · 비동기 처리 · AI 서비스 통합 · Cloud Infrastructure 구성·배포 · Observability · 서비스 통합·운영 검증

**[▶ 시연 영상 보기](https://drive.google.com/file/d/1vU0C4fLHry9KaPiGLD3IHBEen3c5YxGn/preview)** · **[대표 프로젝트 상세](./featured-project.md)** · **[전체 기술 문서](../projects/brainon/README.md)**

#### 01. 주요 구현 및 코드 기여

| 영역 | 구현 및 작업 내용 | 코드 |
| :--- | :--- | :--- |
| **Clinical Backend** | Imaging Order·Study·History·Viewer Session API와 Surgical Planning 기능 구현, 권한·상태·Version 관리 및 임상 데이터 간 정합성 검증 | [Imaging·Surgical Planning](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2) |
| **Medication Safety** | 식약처 DUR OpenAPI 연동, 기준정보 DB 저장·동기화, 처방 안전성 검사 및 CDS Hooks 연계 | [PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) |
| **Assistant & MCP** | Django Assistant API·Assistant Service·MCP Server 연결, 질문 유형별 Tool Routing, Actor·Role·Patient Scope 및 Backend 조회 API 연동 | [Assistant·MCP](https://github.com/brainCDSS/BrainCDSS/commit/a5460a939bcd73243b0a35377b2ba46ecff86ee9) |
| **Asynchronous Processing** | RabbitMQ·Celery Queue/Worker/Beat, Outbox 발행·재시도, AI 분석 상태 및 Attempt 이력 관리 | [Queue Routing](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/config/celery_queues.py) · [Outbox](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/outbox_tasks.py) |
| **Cloud & Integration** | GCP 기반 서비스 환경 구성·배포, Cloud Run 추론 서비스와 FCM 알림 연계, Backend·Frontend·AI 서비스 통합 검증 | [PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36) · [GCP 설정](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/gcp) |
| **Observability** | Grafana 운영 대시보드 7개, 비동기 작업 지표 및 Data Source 구성, 사용자 오류 표시·운영 로그 추적·부분 실패 감지 연계 | [Monitoring·Error Tracing](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6) |
| **Audit & Traceability** | `request_id` 기반 추적, Audit 조회·접근 처리, 사용자용 `ERR-` Tracking Code와 관리자 감사 화면 연결 | [Audit·Request Tracking](https://github.com/brainCDSS/BrainCDSS/commit/4a9e70ece4b55258cab8541f555f3173bc829f53) |

#### 02. 통합 및 검증

| 작업 | 검증 결과 |
| :--- | :--- |
| [PR #35 — DUR·Medication Safety·Imaging·Surgical Planning](https://github.com/brainCDSS/BrainCDSS/pull/35) | Medication Safety 관련 회귀 테스트 **15건 PASS**, MEDM → Medication Safety E2E 확인, Surgical Planning 병합 충돌 해결 및 Backend·Migration 검사 통과 |
| [PR #36 — FCM·Assistant/MCP·Cloud Run 연계](https://github.com/brainCDSS/BrainCDSS/pull/36) | Django Check, Frontend Test/Build, Docker Compose 설정 검증 기록 |
| **Cloud & Operational Validation** | 커스텀 도메인·Health API HTTP `200`, Celery Broker 연결 로그, Private Service Access 연결 생성, Grafana Gateway 실행 및 비인증 요청 HTTP `401` 확인 |

**[BrainOn 설계·구현 과정 및 트러블슈팅 자세히 보기](./featured-project.md)** · [검증 및 코드 기여 상세](../projects/brainon/07-validation/README.md)

---

### Previous GitHub — Python & Data Practice

**GitHub:** [choi-creator07](https://github.com/choi-creator07)

| 저장소 | 내용 | 바로가기 |
| :--- | :--- | :--- |
| **Python Exercises** | Python 문법·문자열·정규표현식, NumPy·Pandas·Matplotlib, openpyxl, Selenium 실습 | [python_ex_2603](https://github.com/choi-creator07/python_ex_2603) |
| **Medical Data Mini Project** | NumPy·Pandas·Matplotlib를 사용한 의료 기초 데이터 분석 노트북 | [py_data_2603](https://github.com/choi-creator07/py_data_2603/blob/main/proj.ipynb) |

#### 기타 실습 코드

- [NumPy 배열·연산 실습](https://github.com/choi-creator07/python_ex_2603/tree/main/numpy)
- [Pandas 데이터 처리 실습](https://github.com/choi-creator07/python_ex_2603/tree/main/pandas)
- [Matplotlib 데이터 시각화 실습](https://github.com/choi-creator07/python_ex_2603/tree/main/matplotlib)
- [openpyxl Excel 처리 실습](https://github.com/choi-creator07/python_ex_2603/tree/main/openpyxl)
- [Selenium 웹 자동화 실습](https://github.com/choi-creator07/python_ex_2603/tree/main/selenium)
- [의료 기초 데이터 분석 노트북](https://github.com/choi-creator07/py_data_2603/blob/main/proj.ipynb)

---

### Additional Details — 구현 범위 및 코드 경로

<details>
<summary><strong>전체 담당 범위 5개 영역 자세히 보기</strong></summary>

> **Backend 개발 · Database · Cloud Infrastructure 구축/배포 · 서비스 통합 및 운영 검증**

| 담당 영역 | 직접 수행한 작업 |
| :--- | :--- |
| **Cloud Infrastructure & Deployment** | GCP VPC·Cloud Run·Cloud SQL·VM 구성 및 배포, HTTPS Load Balancing·VPC Egress·DB 사설 연결 준비·외부 API 통신 점검 — [인프라 상세](../projects/brainon/05-cloud-observability/README.md) |
| **Backend & Database** | Django/DRF 임상 API 구현, PostgreSQL 데이터 설계·연동, Transaction·Row Lock·상태·Version 관리 — [Backend 상세](../projects/brainon/03-backend-ai/README.md) · [데이터 정합성](../projects/brainon/04-data-async/README.md) |
| **Asynchronous Processing** | RabbitMQ·Celery Worker/Beat 구성, DUR 주기 동기화 및 비동기 작업 처리, Outbox·Retry·작업 상태 관리 — [비동기 처리 상세](../projects/brainon/04-data-async/README.md) |
| **AI & Service Integration** | Assistant·MCP·AI 추론·FCM 연계, Frontend·AI 담당자와 API 계약 및 통합 검증 — [AI 서비스 통합 상세](../projects/brainon/03-backend-ai/README.md) |
| **Observability & E2E Validation** | Grafana·Prometheus·Loki·Alloy 구성, `request_id`·AuditLog·오류 추적 및 부분 실패 감지, E2E·트러블슈팅 — [관측성 상세](../projects/brainon/05-cloud-observability/README.md) · [검증 기록](../projects/brainon/07-validation/README.md) |

**확인 가능한 결과:** [기능 통합 및 회귀 테스트(PR #35)](https://github.com/brainCDSS/BrainCDSS/pull/35) · [서비스 연동 검증(PR #36)](https://github.com/brainCDSS/BrainCDSS/pull/36) · [모니터링·오류 추적 구현](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6)

</details>

<details>
<summary><strong>구현 과정에서 다룬 주요 문제 · 4가지</strong></summary>

- **Surgical Planning 상태·버전 및 API Routing**  
  환자·진료·영상·분석 결과 간 참조 정합성 확인, 확정·취소 상태의 변경 제한 및 Version 기반 수정 제어 적용, `dev` 병합 과정에서 실제 구현 API와 Generated/Fallback API의 Routing 우선순위 정리  
  [관련 코드](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2) · [PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) · [Case 06](../projects/brainon/06-troubleshooting/README.md#case-06) · [Case 07](../projects/brainon/06-troubleshooting/README.md#case-07)

- **DUR 기준정보와 처방 검사 연계**  
  식약처 기준정보의 Local DB 저장, 약품·성분 매핑 및 안전성 검사 흐름 연계, 투여기간주의의 허용기간 이내·초과 시나리오 구분 검증  
  [PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) · [Medication Safety 구현](../projects/brainon/03-backend-ai/README.md)

- **Assistant·MCP 요청 Context 전달**  
  Django API·Assistant Service·MCP Server 간 요청 Context 전달 및 Backend 조회 경로 정리, 일반 질문·Patient Tool·Global Tool의 입력 및 접근 조건 분리  
  [관련 코드](https://github.com/brainCDSS/BrainCDSS/commit/a5460a939bcd73243b0a35377b2ba46ecff86ee9) · [Case 05](../projects/brainon/06-troubleshooting/README.md#case-05)

- **사용자 오류 표시와 내부 추적**  
  화면에 표시할 오류 정보와 내부 `request_id`, Audit 조회 및 Grafana 대시보드 연계를 구분해 구현  
  [Monitoring·Error Tracing](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6) · [Audit·Request Tracking](https://github.com/brainCDSS/BrainCDSS/commit/4a9e70ece4b55258cab8541f555f3173bc829f53) · [Case 02](../projects/brainon/06-troubleshooting/README.md#case-02)

**전체 문제 해결 및 설계 개선 사례:** [Engineering Challenges & Troubleshooting — Case 01~07](../projects/brainon/06-troubleshooting/README.md)

</details>

<details>
<summary><strong>주요 코드 위치 바로가기</strong></summary>

| 코드 경로 | 확인할 내용 |
| :--- | :--- |
| [`backend/apps/imaging/`](https://github.com/brainCDSS/BrainCDSS/tree/dev/backend/apps/imaging) | Imaging Order·Study·History·Viewer Session API |
| [`backend/apps/surgical_planning/`](https://github.com/brainCDSS/BrainCDSS/tree/dev/backend/apps/surgical_planning) | 상태·Version·권한 및 Planning 기능 |
| [`backend/apps/medication_safety/`](https://github.com/brainCDSS/BrainCDSS/tree/dev/backend/apps/medication_safety) | 처방 안전성 검사 및 DUR 연계 |
| [`assistant-service/src/`](https://github.com/brainCDSS/BrainCDSS/tree/dev/assistant-service/src) · [`mcp-server/src/`](https://github.com/brainCDSS/BrainCDSS/tree/dev/mcp-server/src) | Assistant 흐름과 MCP 도구 |
| [`backend/config/celery_queues.py`](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/config/celery_queues.py) · [`backend/apps/common/outbox_tasks.py`](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/outbox_tasks.py) | 비동기 Queue Routing·Outbox 발행 및 재시도 |
| [`backend/apps/ai_analysis/tasks/inference.py`](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/ai_analysis/tasks/inference.py) | AI 추론 작업 및 결과·실패 처리 |
| [`infra/gcp/`](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/gcp) | GCP 서비스 배포 및 인프라 설정 |
| [`infra/observability/grafana/dashboards/`](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/observability/grafana/dashboards) | 운영·API·비동기·Audit 대시보드 |
| [`backend/apps/audit/`](https://github.com/brainCDSS/BrainCDSS/tree/dev/backend/apps/audit) | Audit 조회·접근 처리 |
| [`backend/apps/common/dependency_observability.py`](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/dependency_observability.py) | 내부 의존성의 부분 실패 관측 |

</details>

---

### 관련 링크

[BrainOn Repository](https://github.com/brainCDSS/BrainCDSS/tree/dev) · [BrainOn 프로젝트 상세](./featured-project.md) · [Previous GitHub](https://github.com/choi-creator07)

[전체 기술 문서](../projects/brainon/README.md) · [시스템 아키텍처](../projects/brainon/02-architecture/README.md) · [기술 역량](./technical-competencies.md) · [검증 및 코드 기여](../projects/brainon/07-validation/README.md)

---

[← 메인 포트폴리오로 돌아가기](../README.md)
