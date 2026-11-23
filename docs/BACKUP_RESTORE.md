# Backup & Restore of the Databases

> **Status:** The scripts in this document have just been added and **have not yet been run and verified against a real (live) database** (due to the lack of Docker/DB access in the current development environment). Before relying on these tools in real operations, be sure to run the "6. Manual verification procedure" section completely once.

This document explains how to back up and restore the PostgreSQL and MongoDB databases of the INEsCape project.

---

## 1. What is backed up and what is not

| Data source | Backed up? | Tool | Description |
|---|---|---|---|
| PostgreSQL (`POSTGRES_DB`) | ✅ Yes | `pg_dump` / `pg_restore` | Patients' clinical data (Patient, ClinicalData, TreatmentData, GenomicData, etc.) is kept here. |
| MongoDB (`MONGODB_DB`) | ✅ Yes | `mongodump` / `mongorestore` | Metadata/supplementary data kept in Mongo. |
| Redis (cache) | ❌ No | — | Redis is only a cache (`app/core/cache.py`, `app/core/advanced_cache.py`). Its data is disposable and can be rebuilt from PostgreSQL/Mongo; backing it up is neither necessary nor worthwhile. |
| ML model files / MRI images on disk (`models/`, `data/`, `collected_data/`) | ❌ No (outside the scope of this document) | — | These are filesystem items, not databases; they need a separate file backup solution (for example rsync/disk snapshot) that has not been implemented in this change. |

---

## 2. Scripts

| Script | Platform | Action |
|---|---|---|
| `scripts/backup_postgres.sh` / `.ps1` | Linux/macOS · Windows | Takes a dump of PostgreSQL with `pg_dump -Fc` (custom format) into `backups/postgres/<db>_<timestamp>.dump` |
| `scripts/restore_postgres.sh` / `.ps1` | Linux/macOS · Windows | Restores PostgreSQL from a dump file with `pg_restore --clean --if-exists` |
| `scripts/backup_mongo.sh` / `.ps1` | Linux/macOS · Windows | Takes a dump of MongoDB with `mongodump` into `backups/mongo/<timestamp>/` |
| `scripts/restore_mongo.sh` / `.ps1` | Linux/macOS · Windows | Restores MongoDB from a dump folder with `mongorestore --drop` |

### 2.1 Required environment variables

The same names used in `app/core/config.py` and `docker-compose.prod.yml`:

**PostgreSQL:** `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`

**MongoDB:** `MONGODB_HOST`, `MONGODB_PORT`, `MONGODB_DB`, `MONGODB_USER`, `MONGODB_PASSWORD`
(Optional: `MONGODB_AUTH_DB` if the Mongo user authenticates against a database other than `MONGODB_DB`, for example `admin`.)

If any of the required variables is not set, the scripts stop immediately with an error message and a non-zero exit code (fail-fast).

### 2.2 Usage example

```bash
# PostgreSQL backup
export POSTGRES_HOST=localhost POSTGRES_PORT=5432 POSTGRES_DB=inescape \
       POSTGRES_USER=inescape_user POSTGRES_PASSWORD=********
./scripts/backup_postgres.sh
# Output: backups/postgres/inescape_20260712T083000Z.dump

# PostgreSQL restore (first without --yes for a preview)
./scripts/restore_postgres.sh backups/postgres/inescape_20260712T083000Z.dump
./scripts/restore_postgres.sh backups/postgres/inescape_20260712T083000Z.dump --yes

# MongoDB backup
export MONGODB_HOST=localhost MONGODB_PORT=27017 MONGODB_DB=inescape_metadata \
       MONGODB_USER=inescape_user MONGODB_PASSWORD=********
./scripts/backup_mongo.sh
# Output: backups/mongo/20260712T083000Z/

# MongoDB restore
./scripts/restore_mongo.sh backups/mongo/20260712T083000Z
./scripts/restore_mongo.sh backups/mongo/20260712T083000Z --yes
```

The PowerShell equivalent of these commands is available with the `.ps1` extension and the same arguments (for example `.\scripts\backup_postgres.ps1`).

### 2.3 Safety note (Restore is destructive)

Both `restore_*` scripts, **without the `--yes` argument**, only describe what they are going to do and exit without any change to the database. Actual execution (which deletes and replaces existing data with `--clean --if-exists` / `--drop`) happens only when `--yes` is passed.

---

## 3. Operational retention (Backup Retention) versus legal retention (Compliance Retention)

These two concepts should not be confused:

- **`DATA_RETENTION_DAYS = 2555` days (7 years)** in `app/core/config.py` is a **legal/compliance (HIPAA)** setting: the period during which patient records must remain available/recoverable in the production system, not the retention policy for backup files.
- **Retention of operational backup files** (the output of these scripts) is a separate concern: its goal is fast recovery from failure/accidental deletion/data corruption, not long-term legal archiving. Keeping all daily backups for 7 years is both unnecessary and costly (storage space).

### Suggested operational backup retention policy

| Backup type | Frequency | Suggested retention |
|---|---|---|
| Daily | Every night | 14 days |
| Weekly | Sundays | 8 weeks (2 months) |
| Monthly | First of each month | 12 months |

> Note: If there is a legal/compliance need for longer archival retention (in line with the 7 years of `DATA_RETENTION_DAYS`), it must be implemented separately — for example by periodically moving selected monthly backups to cheap, immutable (WORM) archival storage; this is outside the scope of the simple scripts added in this change.

---

## 4. Suggested schedule (cron)

Sample crontab for running both backups daily at a low-traffic hour (for example 02:30 AM server time):

```cron
# Daily PostgreSQL and MongoDB backup — 02:30
30 2 * * * cd /path/to/repo && \
  POSTGRES_HOST=localhost POSTGRES_PORT=5432 POSTGRES_DB=inescape \
  POSTGRES_USER=inescape_user POSTGRES_PASSWORD=xxx \
  ./scripts/backup_postgres.sh >> /var/log/inescape/backup_postgres.log 2>&1

35 2 * * * cd /path/to/repo && \
  MONGODB_HOST=localhost MONGODB_PORT=27017 MONGODB_DB=inescape_metadata \
  MONGODB_USER=inescape_user MONGODB_PASSWORD=xxx \
  ./scripts/backup_mongo.sh >> /var/log/inescape/backup_mongo.log 2>&1
```

Notes:
- It is better to load passwords from a protected env file (`chmod 600`) with `source` rather than putting them directly in the crontab.
- Cleaning up backups older than the retention policy in section 3 (for example with a separate `find backups/postgres -mtime +14 -delete` job) should be scheduled separately from this job.
- For Windows servers, the equivalent can be done with Task Scheduler and the `.ps1` scripts.

---

## 5. Where backup files are stored

By default, the scripts write inside the repository to `backups/postgres/` and `backups/mongo/`. **These folders should not remain on the same disk as the database in the production system** — it is suggested that after each successful run, the generated files be moved to an off-server storage location (for example S3/Object Storage or a separate backup server) so that the backup is available even if the main server is lost entirely. This transfer is not implemented in the current scripts and must be added separately.

---

## 6. Manual verification procedure (required before relying on these scripts)

Since these scripts have not yet been run on a real database, before operational use be sure to perform the following steps once manually (on a test/staging environment, never on production):

1. **Prepare sample data:** Prepare a PostgreSQL and MongoDB sample with a few real/synthetic patient records (you can use `scripts/seed_initial_data.py` or `scripts/generate_synthetic_data.py`).
2. **Record the reference record counts:** Before the backup, record the row counts of a few key tables:
   ```sql
   SELECT count(*) FROM patients;
   SELECT count(*) FROM clinical_data;
   SELECT count(*) FROM treatment_data;
   ```
   And for Mongo:
   ```js
   db.getCollectionNames().forEach(c => print(c, db[c].countDocuments()))
   ```
3. **Run the backup:** Run `./scripts/backup_postgres.sh` and `./scripts/backup_mongo.sh` and make sure the output file/folder is created and its size is non-zero.
4. **Create a separate scratch (test) database:** Create a new, empty PostgreSQL database (for example `inescape_restore_test`) and a new Mongo database name (for example `inescape_metadata_restore_test`). **Never restore a backup directly onto the production database except in a real, approved recovery event.**
5. **Restore onto scratch:**
   ```bash
   POSTGRES_DB=inescape_restore_test ./scripts/restore_postgres.sh backups/postgres/<file>.dump --yes
   MONGODB_DB=inescape_metadata_restore_test ./scripts/restore_mongo.sh backups/mongo/<timestamp> --yes
   ```
6. **Compare the record counts:** Run the same count queries from step 2 on the scratch database and make sure the numbers are exactly equal to the reference values.
7. **Spot-check the content:** Compare a few specific patient records by `patient_id` in the main and scratch databases to make sure the content (not just the count) is correct.
8. **Clean up:** Delete the scratch databases after verification.
9. **Record the result:** Record the result of this test (date, script version, success/failure) in a team log or this document so that it is clear to later readers that these tools have been verified at least once.

Until the steps above have been completed successfully at least once, these scripts should be considered "unverified" and should not be this project's only disaster recovery method.
