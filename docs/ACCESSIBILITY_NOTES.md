# Accessibility Notes — Targeted Review

This document is the result of a **manual and limited** (targeted manual review) review of a few key frontend pages. This review is not a substitute for a full WCAG audit (see the "Limitations" section at the end of the document).

## Method

Because no automated tools were available (`eslint-plugin-jsx-a11y` is not installed, there was no internet access to install it, and no browser was available to run `axe-core`), the review was done solely by careful code reading (manual code read), not by running a linter or an automated testing tool.

## Reviewed files

- `frontend/src/pages/Dashboard.tsx`
- `frontend/src/pages/Patients.tsx`
- `frontend/src/pages/MRIDashboard.tsx`
- `frontend/src/App.tsx` (specifically to find the sign-in/login form)

## Result of the `App.tsx` review

There is no dedicated login form in `App.tsx`; the `/login` route is merely redirected with `<Navigate to="/workflow" replace />` (line 36). So no issue was found to fix in this file, and reviewing a login form was moot.

## Changes applied

### `frontend/src/pages/Dashboard.tsx`

- **Problem:** The rows of the patient analysis table (`TableRow`) were clickable via `onClick` but had no keyboard access — the `<tr>` element is not focusable by default.
- **Location:** About line 714 (the `patientAnalysis.map(...)` block in the "Patient Analysis & Cancer Indicators" table).
- **Fix:** Added `role="button"`, `tabIndex={0}`, a descriptive `aria-label`, and `onKeyDown` to trigger the same action with the `Enter`/`Space` keys.
- Note: The status indicators (`Chip` for genetic/clinical/imaging risk level) all have a text label (such as `HIGH`/`MEDIUM`/`LOW`) in addition to color; so the "reliance on color alone" problem was not observed in this file.

### `frontend/src/pages/Patients.tsx`

- **Problem:** The patient search field (`TextField`) had only a `placeholder` and no visible label (`label`) or `aria-label`; screen reader users usually do not treat a `placeholder` as a reliable substitute for a label.
- **Location:** Line 185 (`<TextField fullWidth placeholder="Search by ID, ...">`).
- **Fix:** Added `label="Search patients"` to the same `TextField`.
- The other items in this file (status chips with a text label, buttons with text) had no problems.

### `frontend/src/pages/MRIDashboard.tsx`

- **Problem 1 (unclear alt):** The alternative text (`alt`) of MRI images contained only the image number (`MRI Image {id}`) and had no information about the relevant patient.
  - **Location:** About line 323 (grid cards) and about line 630 (full report dialog).
  - **Fix:** Changed to `MRI scan for patient {patient_id} (image #{image_id})`.
- **Problem 2 (clickable image without keyboard access):** The thumbnail image of each card and the large image inside the report dialog opened/zoomed with `onClick` but were not focusable.
  - **Location:** About line 320 (grid card) and about line 627 (full report dialog).
  - **Fix:** Added `role="button"`, `tabIndex={0}`, `aria-label` and `onKeyDown` (`Enter`/`Space` keys) with the same behavior as `onClick`.
- **Problem 3 (icon without a label and not focusable):** The zoom icon (`ZoomInIcon`) was used directly with `onClick` on the `<svg>` itself; it was neither a real button nor had an `aria-label`.
  - **Location:** About line 366 (top-right corner of each card's thumbnail image).
  - **Fix:** Replaced with an MUI `IconButton` together with a descriptive `aria-label` (`Zoom into MRI scan for patient {patient_id}`).
- The full-screen image (`Fullscreen Image Dialog`, about line 1012) was left unchanged: this image is display-only (no `onClick` on the image itself) and has a separate "Close" button to close it; since the patient ID is not reliably available in this state (the state holds only the image URL), changing the `alt` here required a larger rewrite that was beyond the scope of this pass.

## Limitations (important)

- This review is **not complete** and covers only 3 to 4 pages of the entire frontend.
- No automated tools (such as `axe-core`, `eslint-plugin-jsx-a11y`, or Lighthouse) were run; only manual code reading was done.
- Testing with a real screen reader (NVDA/JAWS/VoiceOver) has not been done.
- Color contrast, the focus order across the whole application, modal behavior on open/close (focus trap), and full keyboard navigation throughout the application have not been checked.
- Other pages of the project (such as `CDS.tsx`, `PatientData.tsx`, etc.) were not within the scope of this review at all.
- **A full audit according to WCAG 2.1 level AA, preferably with automated tools and testing with a screen reader, is still needed and was beyond the scope of this pass.**
