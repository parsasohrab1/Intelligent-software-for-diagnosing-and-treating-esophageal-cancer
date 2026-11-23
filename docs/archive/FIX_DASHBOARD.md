# Fix: Data Not Loading in the Dashboard

## 🔍 Diagnosing the problem

From the Dashboard screenshot we can see that:
- ✅ The Dashboard works and is displayed
- ✅ The API endpoints respond (Status: 200)
- ❌ All values are 0 (Total Patients: 0, Datasets: 0, ML Models: 0)
- ❌ PostgreSQL is not running
- ❌ There is no data in the database

## 🚀 Solution

### Step 1: Open Docker Desktop

1. **Launch Docker Desktop:**
   - From the Start Menu: search for `Docker Desktop`
   - Or click the Docker icon in the system tray (next to the clock)

2. **Wait:**
   - Docker Desktop must finish starting up completely
   - The Docker icon in the system tray should turn green
   - This may take 1-2 minutes

### Step 2: Start PostgreSQL

```powershell
docker-compose up -d postgres
```

**⏱️ Wait:** 30 seconds until PostgreSQL is fully ready

### Step 3: Initialize the database

```powershell
python scripts/init_database.py
```

This command creates the database tables.

### Step 4: Generate data

```powershell
python scripts/generate_and_display_mri_data.py
```

This script:
- ✅ Generates 50 patients
- ✅ 40% of the patients have cancer (20 patients)
- ✅ 60% of the patients are normal (30 patients)
- ✅ Includes MRI data
- ✅ Saves all the data in the database

## ✅ Result

After completing these steps:
- The **Dashboard** shows patient statistics:
  - Total Patients: 50
  - Cancer Patients: 20
  - Normal Patients: 30
- The **Patients page** shows a list of 50 patients
- **Datasets** and **ML Models** are updated as well

## 🔍 Checking the status

To check that the data has been generated:

```powershell
# Check the number of patients
python -c "import requests; r = requests.get('http://localhost:8001/api/v1/patients/'); print(f'Number of patients: {len(r.json())}')"
```

Or directly in the Frontend:
- Go to the **Dashboard** page
- The values should be updated
- Go to the **Patients** page
- The list of patients should be displayed

## 📝 Full commands (copy-paste)

```powershell
# 1. Start PostgreSQL
docker-compose up -d postgres

# 2. Wait (30 seconds)
Start-Sleep -Seconds 30

# 3. Initialize the database
python scripts/init_database.py

# 4. Generate data
python scripts/generate_and_display_mri_data.py
```

## ⚠️ Important Notes

1. **Docker Desktop must always be running** for PostgreSQL to work
2. **The Backend must be running** (port 8001)
3. **The Frontend must be running** (port 3000)
4. After generating data, **refresh the Dashboard** (Ctrl+F5)

## 🐛 Common problems

### The Dashboard still shows 0
**Solution:**
1. Check that PostgreSQL is running: `docker-compose ps postgres`
2. Check that data has been generated: `python -c "import requests; print(len(requests.get('http://localhost:8001/api/v1/patients/').json()))"`
3. Hard Refresh the Dashboard (Ctrl+F5)
4. Restart the Backend

### Error: "Docker Desktop is not running"
**Solution:** Open Docker Desktop and wait for it to start.

### Error: "Connection refused" in PostgreSQL
**Solution:**
1. Check that Docker Desktop is running
2. Run `docker-compose up -d postgres` again
3. Wait 30 seconds

