# Data Security - HIPAA/GDPR Compliance

This document is a guide to implementing data security for the esophageal cancer diagnosis and treatment system, compatible with the HIPAA (US) and GDPR (Europe) standards.

## Implemented security features

### 1. Encryption

#### Encryption at Rest
- **AES-256**: The AES-256-CBC algorithm is used to encrypt sensitive data
- **Field-level encryption**: PHI (Protected Health Information) fields are encrypted individually
- **Key management**: Encryption keys are managed through environment variables

#### Sensitive fields (PHI Fields)
The following fields are encrypted automatically:
- `patient_id`
- `name`, `first_name`, `last_name`
- `email`
- `phone`, `phone_number`
- `address`, `street_address`, `city`, `zip_code`, `postal_code`
- `ssn`, `social_security_number`
- `medical_record_number`, `mrn`
- `date_of_birth`, `dob`
- `insurance_number`
- `national_id`
- `passport_number`

### 2. Access Control

#### Role-Based Access Control (RBAC)
The system uses role-based access control:

**User roles:**
- `DATA_SCIENTIST`: Access to synthetic and de-identified data
- `CLINICAL_RESEARCHER`: Access to de-identified and synthetic data
- `MEDICAL_ONCOLOGIST`: Full access to patient data (with consent)
- `DATA_ENGINEER`: Full access to data
- `SYSTEM_ADMINISTRATOR`: Full access + user management
- `ETHICS_COMMITTEE`: Access to audit logs and metadata

#### Permission-Based Access
Each endpoint requires a specific permission:
- `READ_DEIDENTIFIED`: Read de-identified data
- `READ_ALL`: Read all data
- `WRITE_ALL`: Write/edit data
- `READ_AUDIT_LOGS`: Read audit logs

### 3. Data Masking and Anonymization

#### Masking levels
- **NONE**: No masking (full access)
- **PARTIAL**: Partial masking (shows the last 4 characters)
- **FULL**: Full masking
- **AGGREGATE**: Aggregate statistics only

#### Role-based masking
- `DATA_SCIENTIST`: Partial masking for patient_id, full masking for personal information
- `CLINICAL_RESEARCHER`: Partial masking for patient_id and name
- `MEDICAL_ONCOLOGIST`: No masking (with consent)
- `SYSTEM_ADMINISTRATOR`: No masking

### 4. Consent Management

#### Consent types
- `DATA_PROCESSING`: Data processing
- `DATA_SHARING`: Data sharing
- `RESEARCH`: Use in research
- `MARKETING`: Use in marketing
- `THIRD_PARTY`: Sharing with third parties

#### Consent statuses
- `GRANTED`: Granted
- `DENIED`: Denied
- `WITHDRAWN`: Withdrawn
- `EXPIRED`: Expired
- `PENDING`: Pending

### 5. Audit Logging

All access to PHI data is logged:
- **Data Access Logging**: All access to patient data
- **User Action Logging**: All user actions
- **Security Event Logging**: Security events
- **Suspicious Activity Detection**: Detection of suspicious activity

### 6. Data Retention & Deletion Policies

#### HIPAA Compliance
- **Retention period**: 7 years (2555 days)
- **Automatic deletion**: Expired data is deleted automatically

#### GDPR Compliance
- **Right to be Forgotten**: Patients can request complete deletion of their data
- **Immediate deletion**: Data is deleted immediately
- **Anonymization option**: Instead of deleting, the data can be anonymized

## API Endpoints

### Consent Management
- `POST /api/v1/consent/grant`: Grant consent
- `POST /api/v1/consent/withdraw`: Withdraw consent
- `GET /api/v1/consent/check/{patient_id}`: Check consent
- `GET /api/v1/consent/patient/{patient_id}`: Get all of a patient's consents

### Data Privacy
- `POST /api/v1/data-privacy/delete-patient-data`: Delete patient data (GDPR)
- `POST /api/v1/data-privacy/cleanup-expired-data`: Clean up expired data
- `GET /api/v1/data-privacy/retention-policy`: Get the data retention policy

### Patient Data (Protected)
- `GET /api/v1/patients/`: List patients (with masking)
- `GET /api/v1/patients/{patient_id}`: Patient information (with masking and access control)
- `POST /api/v1/patients/`: Create a new patient (requires the WRITE_ALL permission)

## Configuration

### Environment variables
```bash
# Encryption
ENCRYPTION_KEY=<32-byte-key-for-AES-256>
HASH_SALT=<salt-for-hashing>

# Security
SECRET_KEY=<jwt-secret-key>
```

### Settings in config.py
```python
USE_AES256_ENCRYPTION: bool = True
DATA_RETENTION_DAYS: int = 2555  # 7 years
ENABLE_DATA_MASKING: bool = True
REQUIRE_CONSENT_FOR_ACCESS: bool = True
```

## Usage in code

### Example: Using Data Masking
```python
from app.core.security.dependencies import get_masked_patient_data
from app.core.security.dependencies import check_patient_access

# In the endpoint
patient = check_patient_access(patient_id, current_user, db)
masked_data = get_masked_patient_data(patient, current_user, db)
return masked_data
```

### Example: Checking consent
```python
from app.core.security.consent_manager import ConsentManager, ConsentType

consent_manager = ConsentManager(db)
has_consent = consent_manager.check_consent(
    patient_id,
    ConsentType.DATA_PROCESSING
)
```

### Example: Encrypting data
```python
from app.core.security.encryption import DataEncryption

encryption = DataEncryption(use_aes256=True)
encrypted_data = encryption.encrypt_dict(patient_data)
```

## Best Practices

1. **Always use dependencies**: Use `require_permission` and `check_patient_access`
2. **Log all access**: All access is logged automatically
3. **Check consent**: Check consent before accessing data
4. **Use masking**: Mask data based on the user's role
5. **Key management**: Keep encryption keys in environment variables

## Compliance with standards

### HIPAA (Health Insurance Portability and Accountability Act)
- ✅ Encryption of PHI data
- ✅ Access control
- ✅ Audit logs
- ✅ Data retention for 7 years
- ✅ Consent management

### GDPR (General Data Protection Regulation)
- ✅ Right to be Forgotten
- ✅ Data Minimization
- ✅ Consent Management
- ✅ Data Portability
- ✅ Privacy by Design

## Security in Production

1. **Encryption keys**: Use a Key Management Service (KMS)
2. **TLS/SSL**: All communications must use HTTPS
3. **Rate Limiting**: Request rate limiting to prevent attacks
4. **Monitoring**: Continuous monitoring of access and security events
5. **Backup Encryption**: Backups must also be encrypted

