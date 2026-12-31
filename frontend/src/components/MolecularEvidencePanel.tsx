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
    return () => { active = false }
  }, [])

  const rows = evidence ? [
    { label: 'Tissue — primary LR (GSE26886)', ...evidence.diagnosis.models.logistic },
    { label: 'Tissue — RF (GSE26886)', ...evidence.diagnosis.models.random_forest },
    { label: 'Tissue — RF confirmation (GSE161533)', ...evidence.independent_confirmation.metrics },
    { label: 'CRT response — LR (internal CV)', ...evidence.crt_response.models.logistic },
    { label: 'CRT response — RF (internal CV)', ...evidence.crt_response.models.random_forest },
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
          {followup ? <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
            Paired confirmation: {followup.tissue_paired_uncertainty.both_specimens_correct}/{followup.tissue_paired_uncertainty.n_patient_pairs} pairs both correct.
            Patient-pair bootstrap AUC 95% interval: {followup.tissue_paired_uncertainty.ci95.roc_auc.map(v => v.toFixed(3)).join("–")}.
            Exploratory nested CV does not establish external response validation.
          </Typography> : <Typography variant="body2" color="text.secondary">Follow-up evidence unavailable.</Typography>}
        </>}
    </CardContent>
  </Card>
}
