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
type External = {
  clinical_release: false
  response: { transport_metrics: Record<string, Scores>; dcf_internal_cv: { metrics: Record<string, Scores> }; matched_regimen: false }
  response_threshold: { target: Scores; threshold: number; exploratory_reuse: true }
  ugiad_classifier: { metrics: Record<string, Scores>; independent_validation: false }
  ugiad_transfer: { eec_positive: { n: number; sensitivity: number }; gastrovision_normal: { n: number; specificity: number }; pooled_metrics: false }
  endoscopy: { external: Record<string, { baseline: Scores; fine_tuned: Scores; all_gates_passed: boolean }>; patient_level_validation: false }
}
type CcrtRadiomics = {
  clinical_release: false; site_independent_validation: false; surgical_pcr: false
  primary: string; patients: number; responders: number; all_gates_passed: boolean
  holdouts: Record<string, Record<string, Scores & { auc_ci95: [number, number] }>>
  exploratory_threshold: { threshold: number; holdouts_reused: true; holdouts: Record<string, Scores> }
}
type Optimization = {
  clinical_release: false; whole_product_trl: 4
  response: { primary: string; threshold: number; all_gates_passed: boolean; holdouts_reused: true; holdouts: Record<string, Scores> }
  image: { selected: string; holdouts_reused: true; patient_level_validation: false; results: Record<string, {
    eec_positive: { n: number; rate: number }; gastrovision_normal: { n: number; rate: number }; ugiad_author_test: Scores
  }> }
}
type Memori = {
  clinical_release: false; whole_product_trl: 4; external_model_validation: false
  site_independent_validation: false; surgical_pcr: false; patient_level_internal_cv: true
  participant_flow: { source_patients: number; eligible_patients: number }
  results: Record<string, { n: number; positive: number; primary: string; all_gates_passed: boolean
    metrics: Record<string, Scores & { auc_ci95: [number, number] }> }>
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
  const [ccrt, setCcrt] = useState<CcrtRadiomics | null>(null)
  const [optimization, setOptimization] = useState<Optimization | null>(null)
  const [memori, setMemori] = useState<Memori | null>(null)
  const [external, setExternal] = useState<External | null>(null)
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
    api.get<External>('/real-data/external-validation', { timeout: 15000 })
      .then(({ data }) => {
        if (active && data.clinical_release === false
          && data.response.matched_regimen === false
          && data.endoscopy.patient_level_validation === false
          && data.ugiad_classifier.independent_validation === false) setExternal(data)
      }).catch(() => { if (active) setExternal(null) })
    api.get<CcrtRadiomics>('/real-data/ccrt-radiomics-validation', { timeout: 15000 })
      .then(({ data }) => {
        if (active && data.clinical_release === false && data.site_independent_validation === false
          && data.surgical_pcr === false) setCcrt(data)
      }).catch(() => { if (active) setCcrt(null) })
    api.get<Optimization>('/real-data/optimization-validation', { timeout: 15000 })
      .then(({ data }) => {
        if (active && data.clinical_release === false && data.whole_product_trl === 4
          && data.response.holdouts_reused === true && data.image.patient_level_validation === false) setOptimization(data)
      }).catch(() => { if (active) setOptimization(null) })
    api.get<Memori>('/real-data/memori-response-validation', { timeout: 15000 })
      .then(({ data }) => {
        if (active && data.clinical_release === false && data.whole_product_trl === 4
          && data.external_model_validation === false && data.site_independent_validation === false
          && data.surgical_pcr === false && data.patient_level_internal_cv === true) setMemori(data)
      }).catch(() => { if (active) setMemori(null) })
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
    ...(external ? [
      { label: 'External cross-regimen pCR — source LR (GSE104958)', ...external.response.transport_metrics.source_nested_lr },
      { label: 'External cross-regimen pCR — source RF (GSE104958)', ...external.response.transport_metrics.source_fixed_rf },
      { label: 'Exploratory source-only threshold (Oita reused)', ...external.response_threshold.target },
      { label: 'DCF-specific nested LR — internal CV', ...external.response.dcf_internal_cv.metrics.nested_lr },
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
          {external ? <>
            <Typography variant="subtitle1" sx={{ mt: 3 }}>External UGIAD image-level neoplasm vs normal</Typography>
            <Box sx={{ overflowX: 'auto' }}>
              <Table size="small" aria-label="Independent endoscopy image cohort">
                <TableHead><TableRow><TableCell>Group / model</TableCell><TableCell align="right">N</TableCell>
                  <TableCell align="right">AUC</TableCell><TableCell align="right">Sensitivity</TableCell>
                  <TableCell align="right">Specificity</TableCell>
                </TableRow></TableHead>
                <TableBody>{Object.entries(external.endoscopy.external).flatMap(([group, value]) => [
                  { name: group + ' — frozen U-Net', ...value.baseline },
                  { name: group + ' — fine-tuned U-Net', ...value.fine_tuned },
                ]).map(row => <TableRow key={row.name}>
                  <TableCell>{row.name}</TableCell><TableCell align="right">{row.n}</TableCell>
                  <TableCell align="right">{row.roc_auc.toFixed(3)}</TableCell>
                  <TableCell align="right">{pct(row.sensitivity)}</TableCell>
                  <TableCell align="right">{pct(row.specificity)}</TableCell>
                </TableRow>)}</TableBody>
              </Table>
            </Box>
            <Typography variant="subtitle1" sx={{ mt: 2 }}>Dedicated UGIAD classifier — author test split (exploratory internal)</Typography>
            <Table size="small" aria-label="UGIAD internal classifier results">
              <TableHead><TableRow><TableCell>Model</TableCell><TableCell align="right">N</TableCell><TableCell align="right">AUC</TableCell><TableCell align="right">Accuracy</TableCell><TableCell align="right">Sensitivity</TableCell><TableCell align="right">Specificity</TableCell></TableRow></TableHead>
              <TableBody>{Object.entries(external.ugiad_classifier.metrics).map(([name, m]) => <TableRow key={name}><TableCell>{name}</TableCell><TableCell align="right">{m.n}</TableCell><TableCell align="right">{m.roc_auc.toFixed(3)}</TableCell><TableCell align="right">{pct(m.accuracy)}</TableCell><TableCell align="right">{pct(m.sensitivity)}</TableCell><TableCell align="right">{pct(m.specificity)}</TableCell></TableRow>)}</TableBody>
            </Table>
            <Typography variant="body2" sx={{ mt: 1 }}>Separate transfer checks (not pooled): EEC positive-frame sensitivity {pct(external.ugiad_transfer.eec_positive.sensitivity)} ({external.ugiad_transfer.eec_positive.n}); GastroVision normal-frame specificity {pct(external.ugiad_transfer.gastrovision_normal.specificity)} ({external.ugiad_transfer.gastrovision_normal.n}).</Typography>
            <Alert severity="warning" sx={{ mt: 1 }}>UGIAD labels are image-level neoplasm/normal, not histology-confirmed cancer or healthy-patient diagnoses. Oita pCR is a different therapy regimen; the DCF model has internal validation only. No clinical release.</Alert>
          </> : <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>External cohort evidence unavailable.</Typography>}
          {ccrt ? <>
            <Typography variant="subtitle1" sx={{ mt: 3 }}>CCRT response — pretreatment CT radiomics (RECIST)</Typography>
            <Typography variant="body2">{ccrt.patients} patients; {ccrt.responders} responders. Primary selected using training CV: {ccrt.primary}.</Typography>
            <Box sx={{ overflowX: 'auto' }}>
              <Table size="small" aria-label="CCRT patient-level research holdouts">
                <TableHead><TableRow><TableCell>Holdout / model</TableCell><TableCell align="right">N</TableCell><TableCell align="right">AUC (95% CI)</TableCell><TableCell align="right">Accuracy</TableCell><TableCell align="right">Sensitivity</TableCell><TableCell align="right">Specificity</TableCell></TableRow></TableHead>
                <TableBody>{Object.entries(ccrt.holdouts).flatMap(([split, models]) => Object.entries(models).map(([name, m]) => <TableRow key={split + name}>
                  <TableCell>{split} / {name}{name === ccrt.primary ? ' (primary)' : ''}</TableCell><TableCell align="right">{m.n}</TableCell><TableCell align="right">{m.roc_auc.toFixed(3)} ({m.auc_ci95.map(v => v.toFixed(3)).join('–')})</TableCell><TableCell align="right">{pct(m.accuracy)}</TableCell><TableCell align="right">{pct(m.sensitivity)}</TableCell><TableCell align="right">{pct(m.specificity)}</TableCell>
                </TableRow>))}</TableBody>
              </Table>
            </Box>
            <Typography variant="body2" sx={{ mt: 1 }}>Exploratory train-OOF threshold {ccrt.exploratory_threshold.threshold.toFixed(3)}, reused holdouts: {Object.entries(ccrt.exploratory_threshold.holdouts).map(([name, m]) => name + ' sensitivity ' + pct(m.sensitivity) + ', specificity ' + pct(m.specificity)).join(' • ')}. Not a new confirmation.</Typography>
            <Alert severity="warning" sx={{ mt: 1 }}>Research gates: {ccrt.all_gates_passed ? 'pass' : 'fail'}. Same-study test and temporal holdout; no external hospital, raw CT, or surgical pCR validation. Not clinical prediction.</Alert>
          </> : <Typography variant="body2" color="text.secondary">CCRT radiomics evidence unavailable.</Typography>}
          {optimization ? <>
            <Typography variant="subtitle1" sx={{ mt: 3 }}>Exploratory optimization — reused holdouts</Typography>
            <Typography variant="body2">CCRT source-only nested selection: {optimization.response.primary}; threshold {optimization.response.threshold.toFixed(3)}.</Typography>
            <Box sx={{ overflowX: 'auto' }}>
              <Table size="small" aria-label="Optimized CCRT holdouts">
                <TableHead><TableRow><TableCell>Holdout</TableCell><TableCell align="right">N</TableCell><TableCell align="right">AUC</TableCell><TableCell align="right">Accuracy</TableCell><TableCell align="right">Sensitivity</TableCell><TableCell align="right">Specificity</TableCell></TableRow></TableHead>
                <TableBody>{Object.entries(optimization.response.holdouts).map(([name,m]) => <TableRow key={name}><TableCell>{name}</TableCell><TableCell align="right">{m.n}</TableCell><TableCell align="right">{m.roc_auc.toFixed(3)}</TableCell><TableCell align="right">{pct(m.accuracy)}</TableCell><TableCell align="right">{pct(m.sensitivity)}</TableCell><TableCell align="right">{pct(m.specificity)}</TableCell></TableRow>)}</TableBody>
              </Table>
              <Table size="small" aria-label="Multi-domain image robustness">
                <TableHead><TableRow><TableCell>Model</TableCell><TableCell align="right">EEC positive ({optimization.image.results.optimized.eec_positive.n}) sensitivity</TableCell><TableCell align="right">GastroVision normal ({optimization.image.results.optimized.gastrovision_normal.n}) specificity</TableCell><TableCell align="right">UGIAD test AUC</TableCell><TableCell align="right">UGIAD test accuracy</TableCell><TableCell align="right">UGIAD test sensitivity</TableCell><TableCell align="right">UGIAD test specificity</TableCell></TableRow></TableHead>
                <TableBody>{Object.entries(optimization.image.results).map(([name,m]) => <TableRow key={name}><TableCell>{name}</TableCell><TableCell align="right">{pct(m.eec_positive.rate)}</TableCell><TableCell align="right">{pct(m.gastrovision_normal.rate)}</TableCell><TableCell align="right">{m.ugiad_author_test.roc_auc.toFixed(3)}</TableCell><TableCell align="right">{pct(m.ugiad_author_test.accuracy)}</TableCell><TableCell align="right">{pct(m.ugiad_author_test.sensitivity)}</TableCell><TableCell align="right">{pct(m.ugiad_author_test.specificity)}</TableCell></TableRow>)}</TableBody>
              </Table>
            </Box>
            <Alert severity="warning" sx={{ mt: 1 }}>CCRT gates {optimization.response.all_gates_passed ? 'pass' : 'fail'}. Image source strata are separate; no patient-level external validation. Prior holdouts were reused, not a clinical release.</Alert>
          </> : <Typography variant="body2" color="text.secondary">Optimization evidence unavailable.</Typography>}
          {memori ? <>
            <Typography variant="subtitle1" sx={{ mt: 3 }}>MEMORI — pretreatment EAC RNA response (nested patient CV)</Typography>
            <Typography variant="body2">{memori.participant_flow.eligible_patients} of {memori.participant_flow.source_patients} patients passed baseline sample QC. PET metabolic response and Becker grade I regression are separate endpoints.</Typography>
            <Box sx={{ overflowX: 'auto' }}>
              <Table size="small" aria-label="MEMORI patient-level internal research validation">
                <TableHead><TableRow><TableCell>Endpoint / model</TableCell><TableCell align="right">N</TableCell><TableCell align="right">AUC (descriptive 95% CI)</TableCell><TableCell align="right">Accuracy</TableCell><TableCell align="right">Sensitivity</TableCell><TableCell align="right">Specificity</TableCell></TableRow></TableHead>
                <TableBody>{Object.entries(memori.results).flatMap(([endpoint, r]) => Object.entries(r.metrics).map(([name, m]) => <TableRow key={endpoint + name}>
                  <TableCell>{endpoint === 'pet_metabolic_response' ? 'PET response' : 'Becker grade I'} / {name}{name === r.primary ? ' (primary)' : ''}</TableCell>
                  <TableCell align="right">{m.n}</TableCell><TableCell align="right">{m.roc_auc.toFixed(3)} ({m.auc_ci95.map(v => v.toFixed(3)).join('–')})</TableCell><TableCell align="right">{pct(m.accuracy)}</TableCell><TableCell align="right">{pct(m.sensitivity)}</TableCell><TableCell align="right">{pct(m.specificity)}</TableCell>
                </TableRow>))}</TableBody>
              </Table>
            </Box>
            <Alert severity="warning" sx={{ mt: 1 }}>Independent source, not external validation of an existing model. Primary gates: {Object.entries(memori.results).map(([name, r]) => name + ': ' + (r.all_gates_passed ? 'pass' : 'fail')).join(' • ')}. Adaptive therapy; neither outcome is surgical pCR. Research only.</Alert>
          </> : <Typography variant="body2" color="text.secondary">MEMORI evidence unavailable.</Typography>}
          {followup ? <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
            Paired confirmation: {followup.tissue_paired_uncertainty.both_specimens_correct}/{followup.tissue_paired_uncertainty.n_patient_pairs} pairs both correct.
            Patient-pair bootstrap AUC 95% interval: {followup.tissue_paired_uncertainty.ci95.roc_auc.map(v => v.toFixed(3)).join("–")}.
            Exploratory nested CV does not establish external response validation.
          </Typography> : <Typography variant="body2" color="text.secondary">Follow-up evidence unavailable.</Typography>}
        </>}
    </CardContent>
  </Card>
}
