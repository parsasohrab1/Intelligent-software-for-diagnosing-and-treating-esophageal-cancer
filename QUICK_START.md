# Quick Guide: Generating Patient Data

## ⚠️ Problem: "No patients found"

To show patients in the list, you need to generate data.

## 🚀 Quick solution

### Step 1: Open Docker Desktop

1. **Launch Docker Desktop:**
   - From the Start Menu: search for `Docker Desktop`
   - Or click the Docker icon in the system tray (next to the clock)

2. **Wait:**
   - Docker Desktop must finish starting up completely
   - The Docker icon in the system tray should turn green
   - This may take 1-2 minutes

### Step 2: Start PostgreSQL

In PowerShell or Terminal:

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
- The **Patients** page shows a list of 50 patients
- The **Dashboard** shows patient statistics
- You can search and view patients

## 🔍 Checking the data

To check that the data has been generated:

```powershell
# Check the number of patients
python -c "import requests; r = requests.get('http://localhost:8001/api/v1/patients/'); print(f'Number of patients: {len(r.json())}')"
```

Or directly in the Frontend:
- Go to the **Patients** page
- The list of patients should be displayed

## ❌ Common problems

### Error: "Docker Desktop is not running"
**Solution:** Open Docker Desktop and wait for it to start.

### Error: "Connection refused" in PostgreSQL
**Solution:**
1. Check that Docker Desktop is running
2. Run `docker-compose up -d postgres` again
3. Wait 30 seconds

### Error: "Table does not exist"
**Solution:**
```powershell
python scripts/init_database.py
```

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

## 🎯 Important note

**Docker Desktop must always be running** for PostgreSQL to work. If you close Docker Desktop, PostgreSQL stops too and the data will not be available.
