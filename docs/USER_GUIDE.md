# User Guide for the Esophageal Cancer Diagnosis and Treatment System

This comprehensive guide is prepared for use of the system by end users (physicians, nurses, radiologists).

## Table of Contents

1. [Getting started](#getting-started)
2. [Patient management](#patient-management)
3. [Image analysis](#image-analysis)
4. [Clinical decision support](#clinical-decision-support)
5. [Real-Time surgical guidance](#real-time-surgical-guidance)
6. [Reporting](#reporting)
7. [Security and privacy](#security-and-privacy)

---

## Getting started

### Logging in

1. Open the browser and go to the system address
2. Enter your username and password
3. Click "Log in"

### Main dashboard

After logging in, the main dashboard includes:
- **Overall statistics**: Number of patients, images, diagnoses
- **Alerts**: Important items requiring attention
- **Quick access**: Important links

---

## Patient management

### Adding a new patient

1. Go to the "Patients" → "Add new patient" menu
2. Fill out the form:
   - Personal information (name, age, sex)
   - Medical history
   - Risk factors
3. Click "Save"

### Viewing patient information

1. Search for the patient in the list
2. Click on the patient's name
3. View:
   - Clinical information
   - Test results
   - Medical images
   - Treatment history

### Adding clinical data

1. Open the patient page
2. Go to the "Clinical data" tab
3. Click "Add new data"
4. Fill in the form and save

---

## Image analysis

### Uploading an image

1. Go to "Images" → "Upload image"
2. Select the patient
3. Select the image type (CT, MRI, Endoscopy)
4. Upload the file
5. Click "Analyze"

### Viewing results

After analysis, the results include:
- **Diagnosis**: Probability of cancer
- **Heatmap**: Important regions of the image
- **Recommendations**: Clinical suggestions

### Using Explainable AI

1. On the results page, click "AI explanations"
2. View:
   - Saliency Maps
   - Important regions
   - Reasons for the AI's decision

---

## Clinical decision support

### Risk prediction

1. Open the patient page
2. Go to "CDS" → "Risk prediction"
3. View:
   - Risk score
   - Contributing factors
   - Recommendations

### Treatment recommendations

1. Go to "CDS" → "Treatment recommendations"
2. View:
   - Treatment options
   - Prioritization
   - Guideline compliance

### Treatment response prediction

1. Go to "CDS" → "Treatment response prediction"
2. View:
   - Probability of a successful response
   - Contributing factors
   - Clinical recommendations

---

## Real-Time surgical guidance

### Use during surgery

1. Connect the system to the endoscope
2. Start the video stream
3. View:
   - Tumor boundaries (red)
   - Safe margin (yellow)
   - Resection contour (green)
   - Depth map

### Interpreting results

- **Red**: Tumor boundaries
- **Yellow**: Safe resection margin
- **Green**: Suggested resection contour
- **Blue-red**: Depth map (blue=superficial, red=deep)

---

## Reporting

### Patient report

1. Open the patient page
2. Click "Report"
3. Select the report type
4. Download the PDF

### Statistical reports

1. Go to "Reports" → "Statistics"
2. Select the time range
3. View the statistics and charts

---

## Security and Privacy

### Access control

- Each user can access only the data they are permitted to see
- Access rights are defined by role

### Consent management

1. Go to "Consent forms"
2. View the status of the patient's consent forms
3. Record a new consent form

### Compliance with standards

The system complies with the following standards:
- HIPAA (United States)
- GDPR (Europe)
- Local standards

---

## Important Notes

### Best practices

1. **Always review the AI results**: AI is an aid, not a replacement for clinical judgment
2. **Use Explainable AI**: To understand the AI's decisions
3. **Keep the data up to date**: Accurate information = better results
4. **Use the training**: Training modules are available

### Support

- **Documentation**: `/docs` for the API
- **Training**: The "Training" menu in the system
- **Technical support**: Contact the IT team

---

## Frequently asked questions

### How can I upload an image?

Go to "Images" → "Upload image" and select the file.

### How accurate are the analysis results?

Accuracy depends on the image quality and the type of cancer. Always combine the results with clinical judgment.

### Can I export the data?

Yes, you can export the data from the "Reports" menu.

---

**Version:** 1.0
**Last updated:** 2024-12-19

