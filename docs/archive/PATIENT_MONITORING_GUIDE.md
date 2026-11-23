# Patient Monitoring Dashboard Guide

## 📊 Introduction

The Patient Monitoring Dashboard is a comprehensive system for tracking and controlling all important patient parameters, including:
- **Vital Signs**
- **Lab Results**
- **Clinical Parameters**
- **Imaging Results**

## 🎯 Features

### 1. Vital Signs

| Parameter | Normal Range | Unit |
|-----------|--------------|------|
| Blood Pressure (Systolic) | 90 - 140 | mmHg |
| Blood Pressure (Diastolic) | 60 - 90 | mmHg |
| Heart Rate | 60 - 100 | bpm |
| Respiratory Rate | 12 - 20 | breaths/min |
| Temperature | 36.1 - 37.2 | °C |
| Oxygen Saturation | 95 - 100 | % |

### 2. Lab Results

| Parameter | Normal Range (Male) | Normal Range (Female) | Unit |
|-----------|---------------------|----------------------|------|
| Hemoglobin | 13.5 - 17.5 | 12.0 - 15.5 | g/dL |
| White Blood Cell Count | 4.0 - 11.0 | 4.0 - 11.0 | ×10³/μL |
| Platelet Count | 150 - 450 | 150 - 450 | ×10³/μL |
| Creatinine | 0.6 - 1.2 | 0.6 - 1.2 | mg/dL |
| Albumin | 3.5 - 5.0 | 3.5 - 5.0 | g/dL |
| AST | 10 - 40 | 10 - 40 | U/L |
| ALT | 7 - 56 | 7 - 56 | U/L |
| C-Reactive Protein | 0 - 3.0 | 0 - 3.0 | mg/L |
| CEA (Tumor Marker) | 0 - 3.0 | 0 - 3.0 | ng/mL |
| CA19-9 (Tumor Marker) | 0 - 37 | 0 - 37 | U/mL |

### 3. Clinical Parameters

| Parameter | Normal Range | Unit |
|-----------|--------------|------|
| BMI | 18.5 - 24.9 | kg/m² |
| Weight Loss | 0 - 5% | % |
| ECOG Performance Status | 0 - 1 | score |
| Pain Score | 0 - 3 | 0-10 scale |

### 4. Imaging Results

| Parameter | Normal Range | Unit |
|-----------|--------------|------|
| Tumor Length | 0 (no tumor) | cm |
| Wall Thickness | 0.3 - 0.5 | cm |
| Lymph Nodes Positive | 0 (no positive nodes) | count |

## 🚀 Access

### Frontend
- **URL:** http://localhost:3000/monitoring
- **Menu:** "Patient Monitoring" in the sidebar

### API Endpoints

1. **Get Patient Monitoring Data:**
   ```
   GET /api/v1/monitoring/patients/{patient_id}/monitoring
   ```

2. **Get All Patients Monitoring:**
   ```
   GET /api/v1/monitoring/patients/monitoring/all?skip=0&limit=100
   ```

3. **Get Normal Ranges:**
   ```
   GET /api/v1/monitoring/normal-ranges
   ```

## 📋 Status Indicators

### Status Types:
- **Normal** (green): The value is within the normal range
- **Abnormal** (yellow): The value is outside the normal range
- **Critical** (red): The value is far outside the range (30% above/below)
- **Missing** (gray): No data is available

## ⚠️ Alerts

The Dashboard automatically creates alerts for:
- Critical values
- Abnormal values
- Missing values for important parameters

## 🎨 Interface Features

1. **Patient Selection:** Dropdown for selecting a patient
2. **Tabbed View:** 
   - Tab 1: Vital Signs
   - Tab 2: Lab Results
   - Tab 3: Clinical Parameters
   - Tab 4: Imaging Results
3. **Status Cards:** Display the patient's Overall Status
4. **Alerts Panel:** Display all alerts
5. **Parameter Table:** A complete table with:
   - Parameter name
   - Current value
   - Normal range
   - Status (normal/abnormal/critical)
   - Last update date

## 📊 Example Response

```json
{
  "patient_id": "P001",
  "patient_name": "John Doe",
  "age": 65,
  "gender": "Male",
  "has_cancer": true,
  "monitoring_date": "2024-12-02",
  "vital_signs": [
    {
      "name": "Blood Pressure (Systolic)",
      "value": 130.0,
      "unit": "mmHg",
      "normal_range": {"min": 90, "max": 140, "unit": "mmHg"},
      "status": "normal",
      "last_updated": "2024-12-01"
    }
  ],
  "lab_results": [...],
  "clinical_parameters": [...],
  "imaging_results": [...],
  "overall_status": "monitoring_required",
  "alerts": [
    "⚠️ Hemoglobin requires attention"
  ]
}
```

## 🔧 Usage

### 1. Selecting a patient
Select the desired patient from the dropdown at the top of the page.

### 2. Viewing the data
- The data is loaded automatically
- Use the tabs to view the different categories

### 3. Checking Alerts
- Alerts are displayed at the top of the page
- The alert color indicates the severity level

### 4. Checking Normal Ranges
- For each parameter, the normal range is displayed in the table
- The Status indicator shows whether the value is within the normal range

## 📝 Important notes

1. **Gender-Specific Ranges:** Hemoglobin has different ranges for men and women
2. **Critical Threshold:** Values 30% above or below the normal range are considered Critical
3. **Missing Data:** If no data is available, the status is displayed as "missing"
4. **Overall Status:** Determined based on the number of abnormal/critical parameters:
   - **Stable:** All parameters are normal
   - **Monitoring Required:** 1-2 abnormal parameters
   - **Intervention Needed:** More than 2 abnormal parameters
   - **Critical:** At least one critical parameter

## 🔄 Data updates

The data is collected from the following sources:
- **Clinical Data:** From the `clinical_data` table
- **Lab Results:** From the `lab_results` table
- **Imaging Data:** From the `imaging_data` table
- **Patient Info:** From the `patients` table

## 🎯 Use in Clinical Practice

This dashboard is for:
- **Daily monitoring** of patients
- **Early detection** of problems
- **Tracking the progress** of treatment
- **Alert generation** for cases needing attention
- **Documentation** for clinical reports

