[← BrainOn Overview](../README.md) · [Portfolio Home](../../../README.md) · [Original Team Repository](https://github.com/brainCDSS/BrainCDSS/tree/dev)

## 05. Cloud Infrastructure & Observability

**GCP 기반 서비스 배포·네트워크 구성·운영 관측성 구축**을 중심으로 Backend·Worker·Database·AI 서비스의 실행 환경과 통신 경로를 구성하고, Metrics·Logs·Audit을 연결하는 운영 추적 체계 구현

| Area | My Engineering Work |
| :--- | :--- |
| **Cloud Deployment** | Cloud Run·Compute Engine·Docker 기반 실행 환경 구성 및 서비스 배포·통합 점검 |
| **Networking & Database** | HTTPS Load Balancing·Direct VPC Egress·Cloud SQL 연결 구성 및 Private IP 전환 준비 |
| **Resource Management** | Cloud Run·VM·Cloud SQL 리소스 사용량 및 비용 점검, 운영 환경 구성 조정 |
| **Operational Visibility** | Prometheus Exporter·Alloy·Loki·Grafana Data Source 및 7개 관리자 대시보드 구성 |
| **Tracing & Error Handling** | `request_id`·AuditLog·Structured Log·사용자 Tracking Code 연계 |
| **Dependency Health** | 서비스 연결 상태 및 HTTP 응답 내부의 부분 실패를 Metrics·Logs·Audit 운영 신호로 분류 |

### 05.1 Cloud Infrastructure & Deployment — 실행 환경 및 서비스 배포

서로 다른 실행 특성을 가진 HTTP 서비스, 장시간 작업, 데이터 저장소 및 운영 도구의 배포 책임 분리

| Component | Runtime / Engineering Scope |
| :--- | :--- |
| **Cloud Run** | React Frontend·Django Backend·FastAPI Inference 서비스 실행 환경 및 배포 설정 연계 |
| **Compute Engine VM** | RabbitMQ·Celery Worker·Beat 및 운영 지원 서비스의 컨테이너 실행 환경 구성 |
| **Cloud SQL (PostgreSQL)** | 임상 데이터·작업 상태·AuditLog 저장, Backend/Worker 접속 설정 및 DB 리소스 관리 |
| **Cloud Storage (GCS)** | 의료영상 AI 분석 Artifact와 추론 결과 연계 |
| **Docker / Compose** | 서비스별 컨테이너 실행 설정, 환경 변수·네트워크·서비스 상태 점검 |
| **HTTPS Load Balancing** | 커스텀 도메인 기반 HTTPS 진입점, URL Map 및 Serverless NEG 구성 |

<details open>
<summary><strong>Deployment & Runtime Management — 배포 및 운영 점검</strong></summary>

| Stage | Engineering Work |
| :--- | :--- |
| Runtime Configuration | 서비스별 실행 환경, DB·Broker·AI 서비스 연결 설정 구분 |
| Deployment | Cloud Run 서비스 배포 설정 및 VM Docker Compose 실행 환경 구성 |
| Connectivity Check | Backend·Worker·Cloud SQL·외부 API의 연결 대상과 접근 조건 점검 |
| Runtime Inspection | Cloud Run Revision·Traffic 설정, VM 컨테이너 상태 및 서비스 로그 확인 |
| Integration Validation | HTTPS 진입점·Health API·서비스 연결 및 배포 후 통합 점검 |

</details>

<details>
<summary><strong>Resource & Cost Management — 클라우드 리소스 및 비용 관리</strong></summary>

| Resource | Optimization Focus |
| :--- | :--- |
| Cloud Run | 서비스별 실행 특성에 따른 인스턴스 및 자원 설정 검토 |
| Compute Engine | RabbitMQ·Worker·운영 도구의 실행 환경과 VM 자원 구성 점검 |
| Cloud SQL | DB 인스턴스 사양·저장 용량·자동 증가 설정 및 연결 구성 검토 |
| Network | 서비스 간 통신 경로와 외부 API 접근 조건을 고려한 네트워크 구성 개선 |

서비스 가용성 및 데이터 저장 요구사항을 고려한 리소스 구성과 운영 비용 검토

</details>

**References:** [GCP Templates](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/gcp) · [Inference Deployment Guide](https://github.com/brainCDSS/BrainCDSS/blob/dev/docs/INFERENCE_CLOUD_RUN_DEPLOYMENT.md) · [Infrastructure Configuration](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra)

---

### 05.2 Network Architecture & Connectivity — 네트워크 및 서비스 연결

사용자 HTTPS 요청, Cloud Run의 VPC Egress, VM의 메시지 브로커 접근, DB 연결 및 외부 API 호출을 경로별로 구분하여 구성·점검

#### HTTPS Entry & Service Routing

```mermaid
flowchart TD
    U["Web / Mobile Client"] --> DNS["brainon.kro.kr"]
    DNS --> LB["HTTPS Load Balancer"]
    LB --> URL["URL Map"]
    URL -->|"/"| FN["Frontend Serverless NEG"]
    URL -->|"/api/*"| BN["Backend Serverless NEG"]
    FN --> FE["React / Cloud Run"]
    BN --> BE["Django / Cloud Run"]
```

| Configuration | Engineering Purpose |
| :--- | :--- |
| Custom Domain / HTTPS | 사용자 요청의 서비스 진입 경로 구성 |
| URL Map | Frontend와 Backend API 요청의 경로 분기 |
| Serverless NEG | Load Balancer와 Cloud Run 서비스 연결 |
| Ingress | 사용자 진입 경로와 서비스 접근 정책 점검 |

<details open>
<summary><strong>VPC / Database / External Connectivity — 서비스별 네트워크 경로</strong></summary>

| Path | Configuration / Engineering Work |
| :--- | :--- |
| **Backend → RabbitMQ** | Backend Cloud Run의 `default` VPC Direct VPC Egress (`private-ranges-only`), VM 사설 IP·Broker 포트·인증 조건 점검 |
| **Worker → RabbitMQ** | VM의 Celery Worker/Beat Broker 연결 설정 및 Worker 연결 로그 확인 |
| **Backend / Worker → Cloud SQL** | 기존 Public IP 연결 구성 및 DB 인증 조건 점검, Private IP 전환을 위한 네트워크 구성 검토 |
| **Private Service Access** | 별도 `brainon-vpc`의 Private Service Access 연결 생성 |
| **Backend / Worker → AI Service** | Cloud Run Inference 호출 주소 및 서비스 접근 조건 점검 |
| **Worker → MFDS DUR OpenAPI** | 외부 기준정보 API 호출 경로와 Outbound 접근 조건 점검 |
| **Cloud NAT / Egress** | 사설 리소스의 외부 API 통신을 위한 NAT 적용 조건 및 Egress 경로 검토 |

**Connectivity Design**

- 사용자 Ingress와 서비스 Outbound Egress의 책임 분리
- 사설 IP 대상 VPC 경로와 공개 IP 대상 통신 경로 구분
- Cloud SQL Private IP 연결을 위한 VPC·Private Service Access 구성 조건 확인
- 서비스 실행 상태와 실제 접근·인증·연결 상태를 구분한 점검

</details>

> 전체 서비스 배치 구조: [02. 시스템 아키텍처](../02-architecture/README.md) · VPC 통신 문제 분석 및 대응: [06. 트러블슈팅](../06-troubleshooting/README.md)

---

### 05.3 Observability Pipeline — Metrics / Logs / Audit 수집 구조

운영 데이터의 성격과 실행 환경에 따라 Metrics·Container Logs·Cloud Run Logs·Audit 데이터의 수집 및 조회 경로 분리

```mermaid
flowchart TB
    API["Django HTTP Metrics"] --> PROM["Prometheus"]
    CELERY["Celery Metrics Exporter"] --> PROM
    MQ["RabbitMQ Metrics"] --> PROM
    PROBE["Service / DB Probes"] --> PROM
    DEP["Dependency Metrics"] --> PROM
    PROM --> GF["Grafana Dashboards"]
    DOCKER["Docker Runtime Logs"] --> ALLOY["Grafana Alloy"]
    ALLOY --> LOKI["Loki"]
    LOKI --> GF
    PG[("PostgreSQL / Audit Data")] --> GF
    GCM["Google Cloud Monitoring"] --> GF
    CR["Cloud Run Structured Logs"] --> CL["Cloud Logging"]
```

| Layer | Implementation |
| :--- | :--- |
| **Metrics — Prometheus** | HTTP 요청·상태·처리시간, Worker/Task·Queue, Service Health 및 DB 연결 지표 수집 설정 |
| **Log Collection — Alloy** | Docker 런타임 로그 수집 및 Loki 전달 파이프라인 구성 |
| **Log Storage — Loki** | 컨테이너 로그 저장 및 요청 식별자 기반 조회 경로 구성 |
| **Visualization — Grafana** | Metrics·Logs·DB·Cloud Monitoring Data Source 및 운영 Dashboard 구성 |
| **Audit — PostgreSQL** | 사용자·Resource·Outcome·Request ID·변경 이력의 저장 및 조회 연계 |
| **Cloud Logging** | Cloud Run의 구조화 stdout 로그 수집 경로 |

<details>
<summary><strong>Metrics Exporters & Data Sources — 수집 및 조회 설정</strong></summary>

| Source | Monitoring Scope |
| :--- | :--- |
| Django HTTP Metrics | API 요청 수·상태 클래스·처리시간 |
| Celery Metrics Exporter | Worker 상태·Task 이벤트·작업 처리 현황 |
| Infrastructure Metrics Exporter | 서비스 연결·DB 및 인프라 상태 확인 |
| Dependency Observability | 하위 서비스의 실패·지연·성능 저하 관련 운영 신호 |
| Prometheus | 시계열 지표 조회 |
| Loki | Docker 구조화 로그 조회 |
| PostgreSQL | 임상 운영 데이터·분석 상태·Audit 데이터 조회 |
| Google Cloud Monitoring | GCP 리소스 운영 지표 조회 설정 |

</details>

#### Logging & Sensitive Data Handling

| Design | Implementation |
| :--- | :--- |
| Metric Label | Route Template 기반 Label 구성으로 요청별 식별값 노출 및 Label Cardinality 관리 |
| Structured Logging | Route·Status·Duration·Request ID 중심의 요청 로그 구성 |
| Sensitive Data | 요청 원문·Header·환자 식별정보의 불필요한 로깅 최소화 |
| Runtime Separation | Docker → Alloy → Loki 및 Cloud Run → Cloud Logging의 실행 환경별 로그 경로 분리 |

**References:** [Prometheus Configuration](https://github.com/brainCDSS/BrainCDSS/blob/dev/infra/observability/prometheus/prometheus.yml) · [Alloy Pipeline](https://github.com/brainCDSS/BrainCDSS/blob/dev/infra/observability/alloy/config.alloy) · [Grafana Data Sources](https://github.com/brainCDSS/BrainCDSS/blob/dev/infra/observability/grafana/provisioning/datasources/brainon-runtime.yaml)

---

### 05.4 Operational Signals & Dashboards — 운영 지표 및 관리자 대시보드

전체 서비스 상태부터 개별 API·비동기 작업·AI 분석·오류 발생 요청까지 단계적으로 확인할 수 있도록 운영 영역별 Dashboard 구성

#### Dashboard Configuration — 7개 관리자 대시보드

| Dashboard | Operational Focus |
| :--- | :--- |
| **Overview** | 전체 서비스 상태 및 주요 운영 지표 요약 |
| **Infrastructure** | Backend·DB·RabbitMQ 및 서비스 연결 상태 |
| **API** | 요청량·2xx/4xx/5xx·처리시간·Endpoint별 요청 상태 |
| **Async** | Celery Worker·Task·Queue 상태 및 실패·재시도 |
| **AI** | AI 분석 요청·처리 상태·추론 결과·작업 이력 |
| **Audit Trace** | `request_id`·Tracking Code·Audit 이벤트 기반 요청 추적 |
| **Incidents** | 오류 및 하위 서비스 이상 상태 확인 |

Dashboard JSON·Data Source 설정을 저장소의 운영 구성 파일로 관리

<details>
<summary><strong>Operational Signals — 영역별 수집·조회 대상</strong></summary>

| Monitoring Domain | Signals | Operational Use |
| :--- | :--- | :--- |
| **Backend / API** | 요청 수·상태 클래스·처리시간 | 요청량 변화 및 오류 구간 분석 |
| **Celery / RabbitMQ** | Worker Online·Active/Pending Task·실패/재시도·Queue 상태 | 작업 적체 및 실행 상태 점검 |
| **PostgreSQL** | DB 용량·연결 수·Commit/Rollback·Deadlock·Probe 상태 | DB 연결·자원·트랜잭션 상태 확인 |
| **AI Analysis** | 분석 상태·작업 시도·추론 서비스 연결·결과 이력 | 장시간 작업 진행 및 실패 분석 |
| **Infrastructure** | 서비스 Health·응답 지연·의존성 연결 오류 | 장애 범위 및 연결 문제 조사 |
| **Audit / Incidents** | Request Correlation·감사 이벤트·오류 Tracking Code | 요청 단위 오류 및 변경 이력 조회 |

</details>

<details>
<summary><strong>Grafana Access Integration — 관리자 운영 화면 연계</strong></summary>

Grafana와 Grafana Gateway의 Docker 실행 환경 구성 및 관리자 접근 경로 점검

| Check | Recorded Result |
| :--- | :--- |
| Grafana container | `running` |
| Grafana Gateway container | `running` |
| Gateway unauthenticated request | HTTP `401` |

</details>

**Code:** [Grafana Dashboards](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/observability/grafana/dashboards) · [HTTP Metrics](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/http_metrics.py) · [Celery Exporter](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/celery_metrics_exporter.py) · [Infrastructure Exporter](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/infra_metrics_exporter.py) · [Monitoring Commit](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6)

---

### 05.5 Request Correlation & Audit — 요청 추적 및 감사 이력

HTTP 요청·비동기 작업·AI Assistant·감사 기록을 동일 요청의 연관 정보로 연결하고 사용자 오류 문의에서 내부 처리 이력을 조회할 수 있도록 추적 체계 구성

```mermaid
flowchart TD
    U["Client Request"] --> MW["Django Correlation Middleware"]
    MW --> ID["Canonical request_id"]
    ID --> API["HTTP Request / Response"]
    ID --> TASK["Celery Task Header"]
    ID --> AST["Assistant / MCP Trace"]
    API --> LOG["Structured Logs"]
    TASK --> AUD["Analysis / AuditLog"]
    AST --> TRACE["Assistant / MCP Trace Context"]
    API --> AUD
    API -->|"오류 응답"| ERR["ERR- Tracking Code"]
    ERR --> UI["사용자 오류 화면"]
    UI -.->|"오류 문의"| OPS["운영자 요청 추적"]
    LOG --> OPS
    AUD --> OPS
    TRACE -.-> OPS
```

| Correlation Element | Responsibility |
| :--- | :--- |
| **`X-Request-ID` / `request_id`** | 내부 기준 요청 식별자 |
| **`X-Trace-ID` / `trace_id`** | 호환 식별자 및 서비스 간 Trace Context 연계 |
| **Celery Task Header** | 최초 HTTP 요청과 비동기 작업 간 식별자 전달 |
| **Structured Log** | Route·Status·Duration 및 요청 식별자 기록 |
| **AuditLog** | Actor·Resource·Outcome·Request ID·변경 전후 데이터 저장 및 조회 |
| **`ERR-` Tracking Code** | 사용자 오류 화면과 내부 요청 추적을 연결하는 표시용 식별자 |

<details open>
<summary><strong>Incident Investigation Flow — 오류 문의 및 요청 단위 조사</strong></summary>

| Step | Investigation |
| :--- | :--- |
| 01 | 사용자 오류 화면의 Tracking Code 확인 |
| 02 | 관련 내부 `request_id` 및 요청 이력 조회 |
| 03 | HTTP Route·응답 상태·처리시간 및 Structured Log 확인 |
| 04 | 연관된 AuditLog·업무 상태·비동기 작업 이력 확인 |
| 05 | 서비스 연결 및 의존성 오류 정보와 함께 문제 범위 분석 |

</details>

**Code:** [Correlation Middleware](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/middleware.py) · [Tracking Code Helper](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/tracking.py) · [Audit Trace Commit](https://github.com/brainCDSS/BrainCDSS/commit/4a9e70ece4b55258cab8541f555f3173bc829f53) · [Monitoring Commit](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6)

---

### 05.6 Dependency Health & Partial Failure Detection — 하위 서비스 오류 관측

HTTP 응답 상태와 내부 의존성의 처리 결과를 분리하여 정상 응답 내부의 실패·지연·성능 저하를 운영 신호로 분류하는 관측성 로직 구현

```mermaid
flowchart TD
    R["API Response"] --> H["HTTP Status / Latency"]
    R --> D["Dependency Result"]
    H --> M["HTTP Metrics"]
    D --> C{"Dependency 상태 분류"}
    C -->|"정상"| OK["정상 처리"]
    C -->|"실패 / 지연 / 성능 저하"| E["Dependency Observability"]
    E --> P["Prometheus Counter"]
    E --> L["Structured Warning Log"]
    E --> A["DEPENDENCY_DEGRADED Audit"]
    M --> G["운영 지표 조회"]
    P --> G
    L --> G
    A --> G
```

| Signal | Operational Meaning |
| :--- | :--- |
| `FAILED` | 하위 서비스 처리 실패 |
| `TIMEOUT` | 의존성 호출 응답 시간 초과 |
| `DEGRADED` | 하위 서비스의 처리 상태 저하 |
| `PARTIAL_FAILURE` | 전체 요청 중 일부 처리 실패 |

| Observation Channel | Engineering Work |
| :--- | :--- |
| **Metrics** | 의존성 오류 상태를 별도 Prometheus Counter로 기록 |
| **Logs** | 오류 유형 및 요청 정보를 구조화 Warning Log로 기록 |
| **Audit** | `DEPENDENCY_DEGRADED` 이벤트를 통한 운영 조사 경로 연계 |
| **Dashboard** | HTTP 상태·의존성 오류·작업 이력을 함께 확인하는 운영 지표 구성 |

**Code:** [Dependency Observability](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/dependency_observability.py) · [Operations Monitoring Commit](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6)

> 문제 상황·원인 분석·개선 과정: [06. 트러블슈팅](../06-troubleshooting/README.md)

---

### 05.7 Implementation & Validation Evidence — 구현 및 검증 근거

#### Deployment & Runtime Validation

| Check | Recorded Result |
| :--- | :--- |
| HTTPS Entry | 커스텀 도메인 서비스 화면 접속 및 HTTP `200` 확인 |
| Backend Health | `/api/v1/health/` HTTP `200` 응답 확인 |
| Message Broker | Celery Worker의 RabbitMQ 연결 로그 확인 |
| Database Networking | `brainon-vpc` Private Service Access 연결 생성 확인 |
| Grafana Runtime | Grafana·Gateway 컨테이너 실행 및 비인증 요청 HTTP `401` 확인 |
| Monitoring Configuration | 7개 관리자 Dashboard JSON 및 Data Source·Exporter 설정 구성 |

#### Selected Code & Configuration

| Engineering Area | Evidence |
| :--- | :--- |
| Cloud Deployment | [GCP Templates](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/gcp) · [Inference Integration PR #36](https://github.com/brainCDSS/BrainCDSS/pull/36) |
| Metrics Collection | [Prometheus](https://github.com/brainCDSS/BrainCDSS/blob/dev/infra/observability/prometheus/prometheus.yml) · [HTTP Metrics](https://github.com/brainCDSS/BrainCDSS/blob/dev/backend/apps/common/http_metrics.py) |
| Log Pipeline | [Alloy Configuration](https://github.com/brainCDSS/BrainCDSS/blob/dev/infra/observability/alloy/config.alloy) |
| Dashboard / Data Sources | [Grafana Dashboards](https://github.com/brainCDSS/BrainCDSS/tree/dev/infra/observability/grafana/dashboards) · [Data Sources](https://github.com/brainCDSS/BrainCDSS/blob/dev/infra/observability/grafana/provisioning/datasources/brainon-runtime.yaml) |
| Runtime / Dependency Monitoring | [Operations Monitoring Commit](https://github.com/brainCDSS/BrainCDSS/commit/c54a26ddf0d123b52ae427902684b332005059a6) |
| Request Tracking / Audit | [Audit Trace Commit](https://github.com/brainCDSS/BrainCDSS/commit/4a9e70ece4b55258cab8541f555f3173bc829f53) |

**Related Engineering Documentation:** [02. 시스템 아키텍처](../02-architecture/README.md) · [04. 데이터 정합성 및 비동기 처리](../04-data-async/README.md) · [06. 트러블슈팅](../06-troubleshooting/README.md) · [07. 검증 및 코드 기여](../07-validation/README.md)

---

[← 04. 데이터 정합성 및 비동기 처리](../04-data-async/README.md) · [BrainOn 목차](../README.md) · [06. 트러블슈팅 →](../06-troubleshooting/README.md)
