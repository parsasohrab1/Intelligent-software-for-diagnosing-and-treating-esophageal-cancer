# Encryption at Rest

## Current status

Previously, the `settings.USE_AES256_ENCRYPTION` flag was defined in `app/core/config.py`, but nowhere in the code was it used; that is, in practice no field was encrypted.

In this change, a generic tool for field-level encryption was added:

- **New file:** `app/core/security/field_encryption.py`
  The `EncryptedString` class (a subclass of `sqlalchemy.types.TypeDecorator`) which, using `cryptography.fernet.Fernet`, encrypts the value when writing to the database and decrypts it when reading. The Fernet key is derived from `settings.ENCRYPTION_KEY` via a SHA-256 hash. If `ENCRYPTION_KEY` is empty, a clear `RuntimeError` is raised at the moment of use (not at import time).

- **Encrypted field:** `User.mfa_secret` in `app/models/user.py`
  This field is the user's secret TOTP/MFA seed and counts as a real secret that must never be stored as plain text in the database. The column was changed from `String(255)` to `EncryptedString(255)`.

⚠️ **Technical note:** The encrypted text (ciphertext) is longer than the original text. The current column length (255 characters) is sufficient for short TOTP values, but if this feature is enabled in production, an Alembic migration is needed to increase the column length (for example `VARCHAR(512)` or `TEXT`). Writing this migration is outside the scope of this change.

## This is not a comprehensive solution

This implementation is a **worked example** on a single field, not a blanket solution for all of the project's sensitive data. To encrypt other fields, this same pattern (`EncryptedString`) must be applied deliberately, field by field, because an encrypted field can no longer be searched or indexed directly in the database.

## Next candidate fields

By searching for `Text`-type columns in `app/models/*.py`, these items were identified as next candidates (all of which may contain free-text clinical notes or a patient's identifying/sensitive information):

| Field | Location (file:line) | Description |
|---|---|---|
| `findings` | `app/models/imaging_data.py:50` | Free-text findings of the imaging report |
| `impression` | `app/models/imaging_data.py:51` | Free-text clinical impression/summary of the radiologist |
| `complication_details` | `app/models/treatment_data.py:57` | Free-text description of treatment complications |

It is recommended that colleagues review these fields and, if necessary, encrypt them with the same `EncryptedString` pattern; especially if these free texts may include personally identifiable patient information (PHI).
