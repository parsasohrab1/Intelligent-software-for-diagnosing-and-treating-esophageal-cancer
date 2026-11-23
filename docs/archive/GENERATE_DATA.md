# Guide to Generating Patient Data

## Problem: No patients found

If you see the message "No patients found" on the Patients page, you need to generate data.

## Setup steps

### Step 1: Open Docker Desktop
- Launch Docker Desktop from the Start Menu
- Wait until it has fully started (the Docker icon in the system tray turns green)

### Step 2: Start PostgreSQL
```powershell
docker-compose up -d postgres
```

**Note:** Wait 30 seconds until PostgreSQL is fully ready.

### Step 3: Initialize the database
```powershell
python scripts/init_database.py
```

This command creates the database tables.

### Step 4: Generate data

**Method 1 (recommended):**
```powershell
python scripts/generate_and_display_mri_data.py
```

This script:
- Generates 50 patients
- 40% of the patients have cancer
- Includes MRI data
- Saves the data in the database

**Method 2 (from the API):**
```powershell
# Using PowerShell
$body = @{
    n_patients = 50
    cancer_ratio = 0.4
    save_to_db = $true
    seed = 42
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8001/api/v1/synthetic-data/generate" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body
```

**Method 3 (from the Frontend):**
- Go to the "Data Generation" page
- Enter the number of patients
- Click "Generate Data"

## Checking the data

After generating data, you can check:

```powershell
# Check the number of patients
python -c "import requests; r = requests.get('http://localhost:8001/api/v1/patients/'); print(f'Patients: {len(r.json())}')"
```

Or directly in the Frontend:
- Go to the "Patients" page
- The list of patients should be displayed

## Common Problems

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

### Data was generated but is not displayed
**Solution:**
1. Restart the Backend
2. Refresh the Frontend (Ctrl+F5)
3. Check that the Backend is connected to PostgreSQL

## Quick commands

```powershell
# Full startup (if everything is ready)
docker-compose up -d postgres
Start-Sleep -Seconds 30
python scripts/init_database.py
python scripts/generate_and_display_mri_data.py
```

## Result

After completing these steps:
- ✅ 50 patients are saved in the database
- ✅ The Patients page shows the list of patients
- ✅ The Dashboard shows patient statistics

