# Update Suggestions and File Checklist

This document is the result of a full codebase review for file consistency and update suggestions.

---

## 1. Current status and corrections made

### 1.1 Cache Warming Service (`app/services/cache_warming_service.py`)

| Item | Status before | Correction |
|------|-----------|--------|
| `_load_dashboard_stats` | Used `Patient.id` and `ImagingStudy` | The Patient model has only `patient_id` (PK); the imaging model is `ImagingData`, not `ImagingStudy`. Changed to `func.count(Patient.patient_id)` and `func.count(ImagingData.image_id)`. |
| `_load_patients_list` | Used `p.id` and `first_name`/`last_name` | The Patient model has no `id` field and no separate name. Changed to `p.patient_id`, displaying `"Patient {patient_id}"` and the status based on `has_cancer`. |
| `_load_synthetic_stats` | Used `SyntheticDataGenerator` and `get_statistics` | The actual class is `EsophagealCancerSyntheticData` and it has no `get_statistics` method. Replaced with a direct query on Patient and ImagingData that returns the statistics. |
| `_load_health_metrics` | Used `HealthChecker` and `get_quick_status` | The actual class is `HealthCheckService` and the `get_quick_status` method does not exist. Changed to `HealthCheckService().get_readiness()`. |

### 1.2 Database Indexes (`app/core/database_indexes.py`)

- **Extra import:** `inspect` from sqlalchemy was unused → removed.
- **Call at startup:** The module only defined the index creation functions and was not called at startup → the `initialize_indexes()` function is now called in `app/main.py` inside the lifespan.

### 1.3 Main (`app/main.py`)

- In the startup event, after `init_db()`, a call to `initialize_indexes()` was added so that the strategic indexes (including partial indexes in PostgreSQL) are built after the tables are created.

---

## 2. Checklist of files related to the added capabilities

| File | Role | Status |
|------|-----|--------|
| `app/core/config.py` | Cache and Cache Warming settings | ✅ The CACHE_* and CACHE_TTL_* settings exist |
| `app/core/advanced_cache.py` | Multi-level cache (L1/L2), compression, the `ml_cached` decorator | ✅ Fully implemented |
| `app/core/cache.py` | Old Redis-only cache | ✅ Kept for backward compatibility; endpoints still use CacheManager |
| `app/core/redis_client.py` | Redis connection | ✅ Unchanged |
| `app/core/database_indexes.py` | Strategic indexes, partial indexes, health report | ✅ Import fixed and called from main |
| `app/services/cache_warming_service.py` | Warming the cache for high-traffic endpoints | ✅ Models, health service and statistics fixed |
| `app/main.py` | Startup: init_db, initialize_indexes, cache warming | ✅ initialize_indexes and cache warming calls added |
| `app/models/patient.py` | Indexes on has_cancer, created_at, age, etc. | ✅ `__table_args__` with Indexes |
| `app/models/imaging_data.py` | Indexes on patient_id, modality, date | ✅ `__table_args__` with Indexes |
| `app/models/clinical_data.py` | Indexes on patient_id, TNM, tumor_location | ✅ `__table_args__` with Indexes |
| `app/models/treatment_data.py` | Indexes on patient_id, response, survival, dates | ✅ `__table_args__` with Indexes |
| `app/models/genomic_data.py` | Indexes on patient_id, pdl1, msi, platform | ✅ `__table_args__` with Indexes (updated) |

---

## 3. Next update suggestions

### 3.1 Cache integration in the API

- **Status:** The `patients`, `ml_models` and `synthetic_data` endpoints use `app.core.cache.CacheManager` (Redis only).
- **Suggestion:** For high-traffic endpoints (for example dashboard, patient list, model list), consider using `app.core.advanced_cache.get_cache_manager()` (multi-level cache + compression).
- **Files:** `app/api/v1/endpoints/patients.py`, `app/api/v1/endpoints/ml_models.py`, `app/api/v1/endpoints/synthetic_data.py`.

### 3.2 Model-level indexes for treatment and genomic

- **Status:** The `treatment_data` and `genomic_data` indexes are defined in the models with `__table_args__` (treatment_data previously, genomic_data added in this update). The `app.core.database_indexes` module is still useful for partial indexes (for example `ix_treatment_complications` with `WHERE treatment_complications = true`) and additional indexes in PostgreSQL, and for `create_all_indexes` / the index health report.

### 3.3 Read Replicas

- **Status:** Implemented. The optional `DATABASE_READ_REPLICA_URL` setting was added in `app/core/config.py`; a separate engine and session for reading (`read_engine`, `SessionLocalRead`, `get_read_db`) are defined in `app/core/database.py`, and when a replica is configured, read-only queries use it.
- **Usage:** In production, by setting the env, for example `DATABASE_READ_REPLICA_URL=postgresql://user:pass@replica-host:5432/db`, the dashboard, statistics, reports and read-only lists use the replica. If it is not set, the primary is used.

### 3.4 API for cache and index status

- **Status:** Implemented. Two endpoints are defined in `app/api/v1/endpoints/admin.py`:
  - **GET /api/v1/admin/cache/stats** — Multi-level cache statistics (L1, L2, compression and hit ratio).
  - **GET /api/v1/admin/database/index-health** — Index health report (`get_index_health_report`: status of the strategic indexes, coverage, and, in PostgreSQL, usage analysis).

### 3.5 Tests

- **Status:** Implemented.
  - **`tests/test_cache_warming_service.py`:** Unit test for `CacheWarmingService` with mocks for the DB and Redis (registering warmers, `warm_startup`, `get_warming_status`, `get_cache_stats`, `_load_cds_services`, being disabled with `CACHE_WARMING_ENABLED=False`).
  - **`tests/test_database_indexes.py`:** Tests for `create_all_indexes` with in-memory SQLite, `create_index_sql`, `get_database_type`, and the structure of `get_index_health_report`.

---

## 4. Summary of corrections applied in this update

1. **cache_warming_service.py:** Fixed references to models and services (Patient/ImagingData, patient_id, HealthCheckService, synthetic statistics with a direct query).
2. **database_indexes.py:** Removed the unused `inspect` import.
3. **main.py:** Call to `initialize_indexes()` in the lifespan at startup.

With these changes, cache warming and the creation of strategic indexes are compatible with the current models and services and run on application startup.
