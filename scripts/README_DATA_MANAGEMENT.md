# Dashboard Data Management
# Dashboard Data Management

A complete guide to saving, cleaning, and restoring dashboard data

## Summary

These scripts allow you to:
1. **Save** all the current database data
2. **Clean** unnecessary data
3. **Restore** the saved data
4. **Configure** the dashboard for live runs with fixed data

## Scripts

### 1. `save_current_data.py` - Save the current data

Saves all the current database data to a JSON file.

```bash
python scripts/save_current_data.py
```

Or with a custom file name:
```bash
python scripts/save_current_data.py --output my_data.json
```

**Output:** A `data_snapshot.json` file containing:
- All patients (Patients)
- All imaging data (Imaging Data)
- All clinical data (Clinical Data)
- All genomic data (Genomic Data)
- All treatment data (Treatment Data)
- All users (Users)

### 2. `clear_unnecessary_data.py` - Clean unnecessary data

Removes unnecessary data from the database:
- Duplicate patients
- Data without a related patient (orphaned data)
- Test data (optional)

```bash
# Clean while keeping the synthetic data (CAN/NOR)
python scripts/clear_unnecessary_data.py

# Full clean (even the synthetic data)
python scripts/clear_unnecessary_data.py --no-synthetic
```

### 3. `restore_saved_data.py` - Restore the saved data

Restores the saved data from the snapshot file.

```bash
# Restore without clearing the existing data
python scripts/restore_saved_data.py

# Restore with clearing the existing data
python scripts/restore_saved_data.py --clear

# Use a custom file
python scripts/restore_saved_data.py --file my_data.json --clear
```

### 4. `setup_live_dashboard_data.py` - Configure the live dashboard

This script performs all the steps automatically:
1. Save the current data
2. Clean unnecessary data
3. Restore the saved data

```bash
python scripts/setup_live_dashboard_data.py
```

## Usage

### Scenario 1: Saving and configuring the current data

```bash
# 1. Save the current data
python scripts/save_current_data.py

# 2. Clean unnecessary data
python scripts/clear_unnecessary_data.py

# 3. Restore the cleaned data (optional)
python scripts/restore_saved_data.py --clear
```

Or all at once:
```bash
python scripts/setup_live_dashboard_data.py
```

### Scenario 2: Restoring data on every run

After running `setup_live_dashboard_data.py`, the system automatically:
- On every dashboard startup, first tries to restore the data from `data_snapshot.json`
- If the snapshot does not exist or the restore fails, generates new data

### Scenario 3: Updating the data

```bash
# 1. Save the new data
python scripts/save_current_data.py

# 2. Reconfigure
python scripts/setup_live_dashboard_data.py
```

## Snapshot file structure

The `data_snapshot.json` file contains:

```json
{
  "metadata": {
    "created_at": "2024-01-01T12:00:00",
    "version": "1.0",
    "description": "Complete database snapshot"
  },
  "data": {
    "patients": [...],
    "imaging_data": [...],
    "clinical_data": [...],
    "genomic_data": [...],
    "treatment_data": [...],
    "users": [...]
  }
}
```

## Important Notes

1. **Backup:** Always save the data before cleaning
2. **Snapshot file:** Keep the `data_snapshot.json` file in version control (git)
3. **Security:** The snapshot file does not contain user passwords (for security)
4. **Automatic restore:** The system automatically restores the data from the snapshot on every startup

## Troubleshooting

### Error saving the data
- Check the database connection
- Check write access to the file path

### Error restoring
- Check that the snapshot file exists
- Check the JSON format of the file
- Check the database connection

### Data is not displayed
- Check the system logs
- Check that the snapshot exists
- Run `restore_saved_data.py` manually

## Complete example

```bash
# 1. Save the current data
python scripts/save_current_data.py

# 2. Configure the live dashboard
python scripts/setup_live_dashboard_data.py

# 3. Start the dashboard
# Backend:
python -m uvicorn app.main:app --reload

# Frontend:
cd frontend
npm start
```

## Related files

- `data_snapshot.json` - The data storage file
- `app/core/database.py` - Automatic restore logic
- `scripts/seed_initial_data.py` - Initial data generation
