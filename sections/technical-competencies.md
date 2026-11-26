[← Portfolio Home](../README.md) · [Featured Project](./featured-project.md) · [Experience](./professional-experience.md) · [Technical Competencies](./technical-competencies.md) · [Projects & Contributions](./projects-contributions.md)

---

## <img src="../assets/icon-skills.png" alt="" width="22" height="22"> Technical Competencies

<img src="../assets/accent-line-beige.png" alt="" width="270" height="6">

### Core Engineering Experience

**Backend 개발·아키텍처 이해를 기반으로 Cloud Infrastructure 구성·배포, 서비스 통합 및 운영 관측성까지 연결한 기술 적용 경험**

| Engineering Area | 실제 적용 경험 | 구현·검증 근거 |
| :--- | :--- | :--- |
| **Cloud Infrastructure & Deployment** | GCP VPC·Cloud Run·Cloud SQL·Compute Engine VM·Docker 환경 구성·배포, HTTPS Load Balancing·VPC Egress·Private Service Access 구성 및 점검, Backend·Worker·DB·추론 서비스·외부 API 통신 경로 분석, 리소스 구성 및 비용 관리 검토 | [인프라 구현 상세](../projects/brainon/05-cloud-observability/README.md) · [GCP 구성](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/gcp) · [서비스 연계 PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36) |
| **Backend Engineering & Data Integrity** | Django/DRF 기반 Imaging·Surgical Planning API 구현, PostgreSQL 연동, JWT/RBAC 기반 인증·권한 공동 구현, `transaction.atomic()`·Row Lock·Version 기반 상태 및 동시성 제어, DUR·Medication Safety·CDS Hooks 연계 | [Backend 구현 상세](../projects/brainon/03-backend-ai/README.md) · [데이터 정합성](../projects/brainon/04-data-async/README.md) · [Imaging·Planning 구현](https://github.com/brainCDSS/BrainCDSS/commit/4936efd42bf8e118b1e2c7bc3aeb70c9811a82e2) · [통합 PR #35](https://github.com/brainCDSS/BrainCDSS/pull/35) |
| **Asynchronous Processing & AI Integration** | RabbitMQ·Celery Worker/Beat·Queue Routing, Outbox 이벤트 발행·Retry·정기 작업 자동화, DUR 동기화, AI 분석 상태·Attempt 이력·실패 처리, Assistant·MCP Context/Scope 기반 Tool Routing 및 AI 추론 서비스 연계·통합 검증 | [비동기 처리 상세](../projects/brainon/04-data-async/README.md) · [AI 서비스 통합](../projects/brainon/03-backend-ai/README.md) · [Assistant·MCP 구현](https://github.com/brainCDSS/BrainCDSS/commit/a5460a939bcd73243b0a35377b2ba46ecff86ee9) · [통합 PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36) |
| **Observability & Operations** | Grafana·Prometheus·Loki·Alloy 및 Exporter 기반 Metrics·Logs 수집 구성, 관리자 Dashboard 7개·Data Source 4개 유형 구성, `request_id`·AuditLog·사용자용 Tracking Code 연계, HTTP 응답 내부 의존성의 부분 실패 분류 및 장애 추적 | [운영 관측성 상세](../projects/brainon/05-cloud-observability/README.md) · [운영 모니터링 구현](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6) · [Audit·오류 추적 구현](https://github.com/brainCDSS/BrainCDSS/commit/4a9e70ece4b55258cab8541f555f3173bc829f53) |

**관련 기술 문서:** [시스템 아키텍처 및 설계 판단](../projects/brainon/02-architecture/README.md) · [기술적 문제 해결 사례 7개](../projects/brainon/06-troubleshooting/README.md) · [검증 및 코드 기여](../projects/brainon/07-validation/README.md)

### Healthcare IT & Infrastructure Operations

| 실무 영역 | 적용 경험 | 상세 |
| :--- | :--- | :--- |
| **Healthcare IT Systems** | EMR·OCS 운영·유지관리, 병원 업무시스템 및 사용자 환경 장애 대응, 기능 개선 요구사항 분석·업체 협업·적용 전후 검증, HW/SW 유지관리 및 사용자 기술지원 | [Professional Experience](./professional-experience.md) |
| **System & Network Operations** | Windows/Linux 물리·가상 서버 운영, Zabbix·Grafana 모니터링, 시스템 자원·서비스 정기점검, 네트워크·IP·방화벽 관리, 백업 상태 점검·NAS 복구 및 Endpoint 관리 | [Professional Experience](./professional-experience.md) |

### Data Analysis & Python Practice

| 분야 | 직접 적용한 기술·작업 | 코드 근거 |
| :--- | :--- | :--- |
| **Data Analysis & Visualization** | NumPy·Pandas 기반 의료 기초 데이터의 배열·DataFrame 처리 및 Matplotlib 분석 결과 시각화, Jupyter Notebook 실습 | [의료 데이터 분석 노트북](https://github.com/choi-creator07/py_data_2603/blob/main/proj.ipynb) · [NumPy](https://github.com/choi-creator07/python_ex_2603/tree/main/numpy) · [Pandas](https://github.com/choi-creator07/python_ex_2603/tree/main/pandas) · [Matplotlib](https://github.com/choi-creator07/python_ex_2603/tree/main/matplotlib) |
| **Python Automation & Excel** | openpyxl을 활용한 Excel 파일 처리와 Selenium 기반 웹 자동화 실습 | [openpyxl 실습](https://github.com/choi-creator07/python_ex_2603/tree/main/openpyxl) · [Selenium 실습](https://github.com/choi-creator07/python_ex_2603/tree/main/selenium) |

### AI Inference Runtime — Service Integration

| Area | Technologies & Integration |
| :--- | :--- |
| **Team Inference Runtime** | PyTorch(`torch`) GPU 추론 환경 의존성, FastAPI·MOSEC 기반 추론 API 구성 |
| **My Engineering Work** | Django Backend의 영상·모델 입력 검증, RabbitMQ/Celery 기반 비동기 추론 요청, 추론 결과·GCS Artifact·분석 상태 연계 및 Cloud Run 서비스 통합 검증 |

**근거:** [AI 추론 서비스 연계 상세](../projects/brainon/03-backend-ai/README.md) · [추론 서비스 GPU 요구사항](https://github.com/brainCDSS/BrainCDSS/blob/dev/inference/requirements/gpu.txt) · [추론 서비스 구성](https://github.com/brainCDSS/BrainCDSS/tree/dev/inference) · [서비스 연계 PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36)

<details>
<summary><strong>기술 영역별 전체 스택 보기 · 11개 영역</strong></summary>

| Engineering Area | Technologies & Competencies |
| :--- | :--- |
| <img src="../assets/icon-backend.png" alt="" width="17" height="17"> **Backend Engineering** | Python · Django · DRF · REST API · Business Logic · API Design |
| <img src="../assets/icon-assistant.png" alt="" width="17" height="17"> **AI Service Integration** | MCP · Vertex AI Gemini · AI Assistant · AI Inference Service Integration · DUR OpenAPI · CDS Hooks |
| <img src="../assets/icon-database.png" alt="" width="17" height="17"> **Database & Data Management** | PostgreSQL · Cloud SQL · Data Modeling · Transactions · Data Integrity · Row Lock · Version Validation |
| <img src="../assets/icon-async.png" alt="" width="17" height="17"> **Asynchronous Processing** | RabbitMQ · Celery · Worker/Beat · Task Scheduling · Automation · Queue Routing · Outbox · Retry |
| <img src="../assets/icon-cloud.png" alt="" width="17" height="17"> **Cloud & Infrastructure** | GCP · VPC · Cloud Run · Cloud SQL · Compute Engine · Cloud Storage · Cloud NAT (Egress 조건 검토) · Load Balancing · Private Service Access · Docker/Compose · Linux |
| <img src="../assets/icon-monitor.png" alt="" width="17" height="17"> **Observability & Monitoring** | Grafana · Prometheus · Loki · Alloy · Zabbix · Exporters · Structured Logging · Dependency Observability |
| <img src="../assets/icon-safety.png" alt="" width="17" height="17"> **Security & Operations** | JWT · RBAC · AuditLog · Request Tracing · Tracking Code · Windows/Linux Server · Network/Firewall · Backup & Recovery · Endpoint Management |
| <img src="../assets/icon-quality.png" alt="" width="17" height="17"> **Development & Collaboration** | Git · GitHub · CI/CD · API Integration · E2E Testing · Troubleshooting |
| <img src="../assets/icon-database.png" alt="" width="17" height="17"> **Data Analysis & Visualization** | NumPy · Pandas · Matplotlib · Jupyter Notebook |
| <img src="../assets/icon-quality.png" alt="" width="17" height="17"> **Python Automation & Excel** | openpyxl · Selenium |
| <img src="../assets/icon-assistant.png" alt="" width="17" height="17"> **AI Inference Runtime (Service Integration)** | PyTorch · FastAPI · MOSEC (Backend 연계·검증 범위) |

</details>

**CI/CD 관련 작업:** Frontend CI 테스트 환경 수정, Django Check·Frontend Test/Build 및 Docker Compose 설정 검증 — [PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36) · [검증 기록](../projects/brainon/07-validation/README.md)

**관련 구현:** [BrainOn 설계·구현 및 트러블슈팅](./featured-project.md) · [BrainOn 전체 기술 문서](../projects/brainon/README.md) · [코드 기여 및 검증 기록](./projects-contributions.md)

---

[← 메인 포트폴리오로 돌아가기](../README.md)
