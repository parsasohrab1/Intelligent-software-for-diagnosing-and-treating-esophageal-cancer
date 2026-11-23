# Commands for Running Steps 1-4

## ⚠️ Step 1: Docker Desktop (requires you)

**You must open Docker Desktop:**

1. From the Start Menu: search for and launch `Docker Desktop`
2. Or click the Docker icon in the system tray (next to the clock)
3. Wait until it is fully started (the icon turns green)
   - This may take 1-2 minutes

## ✅ After Docker Desktop starts

Run these commands in PowerShell:

### Step 2: Start PostgreSQL
```powershell
docker-compose up -d postgres
```

**⏱️ Wait:** 30 seconds until PostgreSQL is fully ready

### Step 3: Initialize the database
```powershell
python scripts/init_database.py
```

### Step 4: Generate data
```powershell
python scripts/generate_and_display_mri_data.py
```

## 📋 Complete commands (copy-paste)

```powershell
# Step 2: Start PostgreSQL
docker-compose up -d postgres

# Wait (30 seconds)
Start-Sleep -Seconds 30

# Step 3: Initialize the database
python scripts/init_database.py

# Step 4: Generate data
python scripts/generate_and_display_mri_data.py
```

## ✅ Checking the result

After running the commands, check:

```powershell
python -c "import requests; r = requests.get('http://localhost:8001/api/v1/patients/'); print(f'Number of patients: {len(r.json())}')"
```

Or in the Frontend:
- Go to the **Dashboard** page and Hard Refresh (Ctrl+F5)
- The values should update

## 🎯 Final result

After completing these steps:
- ✅ 50 patients are stored in the database
- ✅ The Dashboard displays patient statistics
- ✅ The Patients page displays the list of patients

