import { useEffect, useState } from 'react'
import { Alert, Box, Card, CardContent, CircularProgress, Table, TableBody,
  TableCell, TableHead, TableRow, Typography } from '@mui/material'
import api from '../services/api'

type Scores = { n: number; roc_auc: number; accuracy: number; sensitivity: number; specificity: number }
type Followup = {
  clinical_release: false
  response_nested_cv: { external_validation: false; metrics: Scores }
  tissue_paired_uncertainty: { n_patient_pairs: number; both_specimens_correct: number; ci95: Record<string, [number, number]> }
}
type ImagingResult = { images: number; mean_dice: number; mean_iou: number; pixel_sensitivity: number; pixel_specificity: number }
type Additional = {
  clinical_release: false
  response: { ccrt_rnaseq: { metrics: Record<string, Scores> }; blood_precrt: { metrics: Record<string, Scores> }; eac: { response_labels_available: false } }
  transport: { metrics: Scores; independent_pcr_validation: false }
  perfect: { metrics: Record<string, Scores>; external_validation: false }
  imaging: { test: ImagingResult }
  imaging_cnn: { test: ImagingResult }
}
type Evidence = {
  clinical_release: false
  whole_product_trl: number
  data: { accession: string; samples: number; raw_bytes: number }[]
  diagnosis: { all_checks_passed: boolean; models: Record<string, Scores> }
  crt_response: { external_validation: boolean; models: Record<string, Scores> }
  independent_confirmation: { external_cohort: string; all_checks_passed: boolean; metrics: Scores }
  imaging_smoke_test: { images_decoded: number; usage: string }
}

const pct = (n: number) => (n * 100).toFixed(1) + '%'

export default function MolecularEvidencePanel() {
  const [evidence, setEvidence] = useState<Evidence | null>(null)
  const [failed, setFailed] = useState(false)
  const [followup, setFollowup] = useState<Followup | null>(null)
  const [additional, setAdditional] = useState<Additional | null>(null)
  useEffect(() => {
    let active = true
    api.get<Evidence>('/real-data/molecular-validation', { timeout: 15000 })
      .then(({ data }) => {
        if (!active) return
        if (data.clinical_release !== false) { setFailed(true); return }
        setEvidence(data)
      }).catch(() => { if (active) setFailed(true) })
    api.get<Followup>('/real-data/molecular-followup', { timeout: 15000 })
      .then(({ data }) => { if (active && data.clinical_release === false) setFollowup(data) })
      .catch(() => { if (active) setFollowup(null) })
    api.get<Additional>('/real-data/additional-validation', { timeout: 15000 })
      .then(({ data }) => { if (active && data.clinical_release === false) setAdditional(data) })
      .catch(() => { if (active) setAdditional(null) })
    return () => { active = false }
  }, [])

  const rows = evidence ? [
    { label: 'Tissue — primary LR (GSE26886)', ...evidence.diagnosis.models.logistic },
    { label: 'Tissue — RF (GSE26886)', ...evidence.diagnosis.models.random_forest },
    { label: 'Tissue — RF confirmation (GSE161533)', ...evidence.independent_confirmation.metrics },
    { label: 'CRT response — LR (internal CV)', ...evidence.crt_response.models.logistic },
    { label: 'CRT response — RF (internal CV)', ...evidence.crt_response.models.random_forest },
    ...(additional ? [
      { label: 'GSE199630 — ESCC CCRT nested LR', ...additional.response.ccrt_rnaseq.metrics.nested_lr },
      { label: 'GSE43519 — pre-CRT blood nested LR', ...additional.response.blood_precrt.metrics.nested_lr },
      { label: 'GSE165252 — EAC CRT + atezolizumab nested LR', ...additional.perfect.metrics.nested_lr },
      { label: 'ESCC pCR → CCRT exploratory transfer', ...additional.transport.metrics },
    ] : []),
    ...(followup ? [{ label: 'CRT response — exploratory nested CV', ...followup.response_nested_cv.metrics }] : []),
  ] : []

  return <Card sx={{ mb: 3 }}>
    <CardContent>
      <Typography variant="h6" gutterBottom>Real-data molecular research evidence</Typography>
      {failed ? <Alert severity="warning">Evidence unavailable. No results inferred.</Alert>
        : !evidence ? <CircularProgress size={24} />
        : <>
          <Alert severity="warning" sx={{ mb: 2 }}>
            Research only. Integrated product TRL {evidence.whole_product_trl}; no clinical release.
            Tissue classification is not cancer screening or a treatment recommendation.
          </Alert>
          <Typography variant="body2" sx={{ mb: 1 }}>
            {evidence.data.map(d => d.accession + ' (' + d.samples + ' specimens)').join(' • ')}
          </Typography>
          <Box sx={{ overflowX: 'auto' }}>
            <Table size="small" aria-label="Retrospective molecular model performance">
              <TableHead><TableRow>
                <TableCell>Model and evaluation</TableCell><TableCell align="right">N</TableCell>
                <TableCell align="right">AUC</TableCell><TableCell align="right">Accuracy</TableCell>
                <TableCell align="right">Sensitivity</TableCell><TableCell align="right">Specificity</TableCell>
              </TableRow></TableHead>
              <TableBody>{rows.map(row => <TableRow key={row.label}>
                <TableCell>{row.label}</TableCell><TableCell align="right">{row.n}</TableCell>
                <TableCell align="right">{row.roc_auc.toFixed(3)}</TableCell>
                <TableCell align="right">{pct(row.accuracy)}</TableCell>
                <TableCell align="right">{pct(row.sensitivity)}</TableCell>
                <TableCell align="right">{pct(row.specificity)}</TableCell>
              </TableRow>)}</TableBody>
            </Table>
          </Box>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
            Primary LR gate: {evidence.diagnosis.all_checks_passed ? 'pass' : 'fail'}.
            Independent RF research gate: {evidence.independent_confirmation.all_checks_passed ? 'pass' : 'fail'}.
            CRT external validation: {evidence.crt_response.external_validation ? 'available' : 'not available'}.
            CT: {evidence.imaging_smoke_test.images_decoded} real slices decoded (ingestion only).
          </Typography>
          {additional ? <>
            <Typography variant="subtitle1" sx={{ mt: 3 }}>EEC-2022 lesion localization (positive frames only)</Typography>
            <Box sx={{ overflowX: 'auto' }}>
              <Table size="small" aria-label="Endoscopy lesion localization research">
                <TableHead><TableRow><TableCell>Model</TableCell><TableCell align="right">Test frames</TableCell>
                  <TableCell align="right">Dice</TableCell><TableCell align="right">IoU</TableCell>
                  <TableCell align="right">Pixel sensitivity</TableCell><TableCell align="right">Pixel specificity</TableCell>
                </TableRow></TableHead>
                <TableBody>{[{name: 'RF pixel baseline', ...additional.imaging.test},
                    {name: 'Compact U-Net', ...additional.imaging_cnn.test}].map(row =>
                  <TableRow key={row.name}><TableCell>{row.name}</TableCell><TableCell align="right">{row.images}</TableCell>
                    <TableCell align="right">{row.mean_dice.toFixed(3)}</TableCell><TableCell align="right">{row.mean_iou.toFixed(3)}</TableCell>
                    <TableCell align="right">{pct(row.pixel_sensitivity)}</TableCell><TableCell align="right">{pct(row.pixel_specificity)}</TableCell>
                  </TableRow>)}</TableBody>
              </Table>
            </Box>
            <Alert severity="warning" sx={{ mt: 1 }}>Separate cohorts and endpoints; no external surgical pCR validation. EEC pixel localization is not patient-level diagnosis. GSE207526 expression acquired but response labels unavailable.</Alert>
          </> : <Typography variant="body2" color="text.secondary">Additional cohort evidence unavailable.</Typography>}
          {followup ? <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
            Paired confirmation: {followup.tissue_paired_uncertainty.both_specimens_correct}/{followup.tissue_paired_uncertainty.n_patient_pairs} pairs both correct.
            Patient-pair bootstrap AUC 95% interval: {followup.tissue_paired_uncertainty.ci95.roc_auc.map(v => v.toFixed(3)).join("–")}.
            Exploratory nested CV does not establish external response validation.
          </Typography> : <Typography variant="body2" color="text.secondary">Follow-up evidence unavailable.</Typography>}
        </>}
    </CardContent>
  </Card>
}
