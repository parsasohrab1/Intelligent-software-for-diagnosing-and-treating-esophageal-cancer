# INEsCape Product Optimization Suggestions

This document compiles optimization suggestions in the areas of **performance, scalability, UX/UI, security and infrastructure** for the INEsCape product (esophageal cancer diagnosis and treatment).

---

## 1. Backend and API optimization

### 1.1 Caching and data retrieval

| Suggestion | Description | Priority | Current status |
|---------|--------|--------|------------|
| **Integrate multi-level caching in the API** | Use `advanced_cache.get_cache_manager()` (L1+L2+compression) in high-traffic endpoints instead of Redis alone | High | Done: health_check and high-traffic endpoints use `get_cache_manager()` |
| **Cache statistics and index health API** | The `/api/v1/admin/cache/stats` and `/api/v1/admin/database/index-health` endpoints for monitoring | Medium | Done: the admin router was added |
| **Read Replicas** | Read from a replica for reports and the dashboard; set `DATABASE_READ_REPLICA_URL` in config | Medium | Supported: `get_read_db()` and `SessionLocalRead`; dashboard and dashboard/stats use the replica |
| **Consistent pagination** | Standardize cursor/offset and the maximum page size in all lists | Medium | Done: `app.core.pagination` with `DEFAULT_PAGE_SIZE=20` and `MAX_PAGE_SIZE=100`; patients and imaging updated |

### 1.2 Asynchronous processing and queues

| Suggestion | Description | Priority | Current status |
|---------|--------|--------|------------|
| **Kafka/RabbitMQ for async processing** | Queue for: MRI image processing, real-time notifications, data synchronization between services | High | Infrastructure exists: `app.services.messaging.message_queue` (Kafka/RabbitMQ); MLOps uses it; a job of type `mri_processing` can publish to the `imaging_data` queue |
| **Celery or Background Tasks** | For: heavy ML model inference, heavy reporting, sending notifications; prevents the API from blocking | High | FastAPI BackgroundTasks in synthetic-data and data-collection; a background job service was added for report/inference/mri_processing |
| **Job status and result** | An endpoint for job status (pending/running/done) and retrieving the final result (for example `/jobs/{id}`) | Medium | Done: `POST /api/v1/jobs` and `GET /api/v1/jobs/{job_id}`; pending/running/done/failed status and result in `app.services.job_store` |

### 1.3 Database and queries

| Suggestion | Description | Priority | Current status |
|---------|--------|--------|------------|
| **Partial indexes (PostgreSQL)** | Conditional indexes via `database_indexes.create_all_indexes()` at startup; ensure it runs in production | High | Done: `main.py` calls `initialize_indexes()` at startup |
| **Eager loading / avoiding N+1** | Use `joinedload`/`selectinload` in queries involving patient + imaging + clinical | Medium | Done: the `GET /patients/{id}/combined` endpoint with `selectinload(Patient.imaging_data, ...)` runs one query for patient + relationships |
| **Query timeout** | Set a timeout for heavy queries to prevent connection hangs | Low | Done: `QUERY_TIMEOUT_SECONDS` in config; `statement_timeout` is set for PostgreSQL in `get_db()` and `get_read_db()` |
| **Index usage statistics** | Use `database_indexes.analyze_index_usage()` in production and drop unused indexes | Low | Available: the output of `GET /api/v1/admin/database/index-health` includes `usage_analysis` (PostgreSQL) for reviewing unused indexes |

### 1.4 ML and Inference

| Suggestion | Description | Priority | Current status |
|---------|--------|--------|------------|
| **Model caching / warm-up** | Load frequently used models into memory at startup and keep them in cache | High | Done: in-memory cache of loaded models (`_loaded_models`); `warm_up_best_model()` at startup; `/predict` uses the same cache |
| **Inference in a worker** | Move heavy inference to Celery/a worker so the API stays light | High | A job path exists: `POST /api/v1/jobs` with `type: "inference"` and polling with `GET /api/v1/jobs/{id}`; heavy inference can be handed to a job |
| **Batching for inference** | Where possible, batch processing of images for better GPU/CPU efficiency | Medium | Done: `/predict/batch` with a single model load and `model.predict(feature_df)` on the batch; supports `features_list` or `data_path` (CSV) |
| **ONNX / TensorRT** | Export the model to ONNX or optimize with TensorRT for faster inference | Medium | Stub only: references to TensorRT/ONNX in `edge_computing.py`; real model export/optimization has not been implemented |

---

## 2. Frontend optimization

### 2.1 Performance and Data Fetching

| Suggestion | Description | Priority | Current status |
|---------|--------|--------|------------|
| **React Query or SWR** | Client-side caching, retry, revalidation and fewer duplicate requests | High | Done: React Query in main; Dashboard with useQuery for stats; Patients with useQuery for the list and invalidateQueries after generate |
| **Code splitting and Lazy loading** | `React.lazy` and `Suspense` for routes and heavy components; reduces the initial bundle | High | Done: all pages with `React.lazy` and `Suspense` with a fallback in `App.tsx` |
| **Virtual scrolling** | For long lists (patients, models, images) with a library such as react-window or TanStack Virtual | High | Done: `@tanstack/react-virtual` on the Patients page; for lists of more than 80 items only the visible rows are rendered |
| **Image optimization** | Use WebP, lazy loading of images, appropriate sizes and a CDN if possible | Medium | Done: `loading="lazy"` for MRI images in MRIDashboard; WebP/CDN can be added in the backend serving |

### 2.2 UX/UI

| Suggestion | Description | Priority | Current status |
|---------|--------|--------|------------|
| **Dark mode** | On the roadmap; integrated with the theme and saving the user's preference | Medium | A theme exists in `theme.ts`; the toggle and saving of the user's preference are not implemented |
| **Progressive Web App (PWA)** | Service worker, installation on the device, improved mobile experience | Medium | Not implemented (no manifest or service worker) |
| **Offline capability** | Viewing cached data and an "offline" status with user guidance | Medium | Not implemented |
| **Accessibility (WCAG 2.1)** | Contrast, focus, ARIA roles, keyboard, and testing with a screen reader | High (for a medical product) | MUI provides some accessibility; a formal WCAG and ARIA review has not been done |
| **Skeleton / Loading states** | Replace the spinner with a skeleton for a better sense of the page structure | Low | CircularProgress is used on most pages; skeleton is not used |
| **Error boundaries and error messages** | Understandable messages and troubleshooting guidance for the user | Medium | `ErrorBoundary` is used in `App.tsx` for the CDS route; extending it to the rest and adding guidance messages can be done |

### 2.3 Architecture and maintenance

| Suggestion | Description | Priority | Current status |
|---------|--------|--------|------------|
| **Global state structure** | If it grows, use Zustand/Redux for shared state and to avoid prop drilling | Low | Zustand is among the dependencies; shared global state is not used (currently local state and React Query) |
| **TypeScript strict** | Enable strict mode and reduce `any` for better maintainability | Medium | Done: `strict: true` and `noUnusedLocals`/`noUnusedParameters` are enabled in `tsconfig.json` |

---

## 3. Security and compliance

| Suggestion | Description | Priority | Current status |
|---------|--------|--------|------------|
| **More precise rate limiting** | Limits by endpoint and user role (for example, stricter limits for export and inference) | High | Done: `RateLimitMiddleware` with per-endpoint limits; limits by user role can be added |
| **Audit log for access to sensitive data** | Recording access to the patient record and images for HIPAA/GDPR | High | Done: `audit_logger` and the `/api/v1/audit` endpoints; patient access is recorded in dependencies |
| **Input validation and sanitization** | Validating and sanitizing input in all public endpoints and file handling | High | Pydantic for validation; explicit sanitization in sensitive endpoints can be reviewed |
| **Security headers** | HSTS, CSP, X-Frame-Options, etc. via middleware (partially present; review the list) | Medium | Done: `security_headers.apply_security_headers` in middleware; HSTS, CSP, X-Frame-Options in config |
| **Encryption at rest** | For sensitive fields in the DB and stored files (with regard to USE_AES256_ENCRYPTION) | Medium | `USE_AES256_ENCRYPTION` in config; a real implementation in the storage layer can be extended |

---

## 4. Infrastructure and operations

| Suggestion | Description | Priority | Current status |
|---------|--------|--------|------------|
| **Separate health checks** | Separate liveness (fast) from readiness (dependent on DB/Redis/MQ) for Kubernetes | Medium | Done: `/api/v1/health/liveness` (fast) and `/api/v1/health/readiness` (dependent on DB/Redis/Mongo) in `health.py` |
| **Distributed tracing** | OpenTelemetry or Jaeger for tracing a request across several services | Medium | Not implemented |
| **Structured logging** | JSON logs with a correlation id for search and analysis in production | Medium | Standard Python logging; JSON and correlation id are not implemented |
| **Resource limits in K8s** | Define request/limit for CPU and memory for the API and workers | Medium | Not defined in the repo; can be added in k8s/ |
| **Backup and recovery** | A backup strategy for PostgreSQL and MongoDB and a recovery test | High | Not implemented in the repo; the strategy and scripts can be documented |
| **Feature flags** | For gradual rollout of new capabilities and A/B tests (with regard to AB_TESTING_ENABLED) | Low | `AB_TESTING_ENABLED` in config; an A/B service exists in mlops |

---

## 5. Clinical experience and accuracy

| Suggestion | Description | Priority | Current status |
|---------|--------|--------|------------|
| **Model output explanation (XAI)** | Show the reason for the recommendation/diagnosis to the physician (an xai section exists; UI integration) | High | Done: xai endpoints and `SHAPVisualization` in CDS; UI integration exists for CDS |
| **Model and result versioning** | Store the model version used in each prediction for traceability and auditing | Medium | A model registry and model metadata exist; storing the version in each prediction can be extended in monitoring |
| **Warning for incomplete data** | When the CDS input is incomplete, show a clear warning to the user | Medium | Can be added in the CDS and backend |
| **Time limit for real-time prediction** | Respect REALTIME_MAX_LATENCY_MS and a fallback in case of delay | Medium | `REALTIME_MAX_LATENCY_MS` in config; compliance and a fallback in the realtime endpoint can be added |

---

## 6. Suggested prioritization (summary)

### Phase 1 (1–2 months) – Performance and stability
1. Integrate multi-level caching in high-traffic APIs
2. Celery/Background Tasks for heavy inference and reporting
3. React Query/SWR and lazy loading in the frontend
4. Virtual scrolling for long lists
5. Unit and integration tests for cache warming and indexes

### Phase 2 (2–4 months) – Queue and real-time
1. Use Kafka/RabbitMQ for async processing of images and notifications
2. Job status and result API
3. Read replicas and the index/cache health endpoint
4. Improve Accessibility (WCAG 2.1) and Dark mode

### Phase 3 (4–6 months) – Scale and experience
1. PWA and offline capability
2. Distributed tracing and structured logging
3. Model optimization (ONNX/TensorRT) and batching
4. Backup and recovery and security hardening (audit, rate limit, validation)

---

## 7. References to related documents

- **UPDATE_SUGGESTIONS.md** – Technical update suggestions and file checklist
- **PERFORMANCE_IMPROVEMENTS.md** – Work done on caching and connection pools
- **DEVELOPMENT_ROADMAP.md** – Development roadmap
- **NEXT_STEPS.md** – Short-term priorities

By gradually implementing these suggestions, the performance, scalability and user experience of the INEsCape product will improve significantly.
