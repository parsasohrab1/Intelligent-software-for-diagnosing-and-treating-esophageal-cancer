import { useState, useEffect } from 'react'
import { useQuery } from 'react-query'
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  CircularProgress,
  Alert,
  Button,
  Chip,
  LinearProgress,
  Stepper,
  Step,
  StepLabel,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Divider,
} from '@mui/material'
import {
  People as PeopleIcon,
  Science as ScienceIcon,
  Psychology as PsychologyIcon,
  LocalHospital as HospitalIcon,
  Refresh as RefreshIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
} from '@mui/icons-material'
import api from '../services/api'

interface DashboardStats {
  total_patients: number
  cancer_patients: number
  normal_patients: number
  total_datasets: number
  total_models: number
  total_cds_services: number
}

interface PatientAnalysis {
  patient_id: string
  age: number
  gender: string
  has_cancer: boolean
  cancer_type?: string
  risk_score: number
  indicators: {
    genetic: {
      mutations: number
      pdl1_status?: string
      msi_status?: string
      risk_level: 'low' | 'medium' | 'high'
    }
    clinical: {
      t_stage?: string
      n_stage?: string
      m_stage?: string
      tumor_length?: number
      risk_level: 'low' | 'medium' | 'high'
    }
    imaging: {
      findings?: string
      impression?: string
      tumor_length?: number
      lymph_nodes?: number
      risk_level: 'low' | 'medium' | 'high'
    }
  }
  progression_path: {
    stage: string
    date: string
    description: string
  }[]
}

const defaultStats: DashboardStats = {
  total_patients: 0,
  cancer_patients: 0,
  normal_patients: 0,
  total_datasets: 0,
  total_models: 0,
  total_cds_services: 0,
}

export default function Dashboard() {
  const { data: statsFromQuery, isLoading: loadingStats } = useQuery(
    ['dashboard', 'stats'],
    () => api.get<DashboardStats>('/patients/dashboard/stats', { timeout: 60000 }).then((r) => r.data),
    { staleTime: 2 * 60 * 1000, retry: 1 }
  )
  const [stats, setStats] = useState<DashboardStats>(defaultStats)
  const [patientAnalysis, setPatientAnalysis] = useState<PatientAnalysis[]>([])
  const [selectedPatient, setSelectedPatient] = useState<PatientAnalysis | null>(null)
  const [loading, setLoading] = useState(true)
  const [loadingAnalysis, setLoadingAnalysis] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (statsFromQuery) setStats(statsFromQuery)
  }, [statsFromQuery])

  const fetchDashboardData = async () => {
    setLoading(true)
    setLoadingAnalysis(true)
    setError(null)

    try {
      // Use cached stats from React Query when available to avoid duplicate request
      let statsData: DashboardStats = statsFromQuery ?? defaultStats
      if (!statsFromQuery) {
        const statsRes = await Promise.allSettled([
          api.get('/patients/dashboard/stats', { timeout: 60000 })
        ]).then(results => results[0]).catch(() => ({ status: 'rejected' }))
        if (statsRes && 'value' in statsRes && statsRes.value?.data) {
          statsData = statsRes.value.data
        } else if (statsRes && 'data' in statsRes && (statsRes as any).data) {
          statsData = (statsRes as any).data
        }
      }
      setStats(statsData)
      setLoading(!!statsFromQuery ? false : true)

      // Fetch patients data in parallel (for analysis)
      const patientsRes = await Promise.allSettled([
        api.get('/patients/dashboard', { params: { limit: 20 }, timeout: 60000 }) // 60s timeout (increased for reliability)
      ]).then(results => results[0]).catch(() => ({ status: 'rejected', value: { data: [] } }))

      // Process patients data (only for analysis, not for stats)
      let patientsData: any[] = []
      if (patientsRes && 'value' in patientsRes && patientsRes.value?.data) {
        patientsData = Array.isArray(patientsRes.value.data) 
          ? patientsRes.value.data 
          : []
      } else if (patientsRes && 'data' in patientsRes && Array.isArray(patientsRes.data)) {
        patientsData = patientsRes.data
      }

      // Do not infer or fabricate patient-specific clinical findings from identifiers.
      // Risk scores, staging, genomic/imaging indicators and progression timelines
      // must come from validated clinical services or reviewed patient records.
      setPatientAnalysis([])
      setSelectedPatient(null)
    } catch (err: any) {
      console.error('Error fetching dashboard data:', err)
      setError('بخشی از داده‌ها بارگذاری نشد. اتصال به سرور را بررسی کنید.')
      // Still set default stats so UI can render
      setStats({
        total_patients: 0,
        cancer_patients: 0,
        normal_patients: 0,
        total_datasets: 0,
        total_models: 0,
        total_cds_services: 0,
      })
      setPatientAnalysis([])
    } finally {
      setLoading(false)
      setLoadingAnalysis(false)
    }
  }

  const handleGenerateData = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await api.post('/patients/seed-data', {}, { timeout: 120000 })
      console.log('Data generation response:', response.data)
      
      // Wait a moment for data to be committed
      await new Promise(resolve => setTimeout(resolve, 2000))
      
      // Reload dashboard data
      await fetchDashboardData()
    } catch (err: any) {
      console.error('Error generating data:', err)
      const errorMessage = err.response?.data?.detail || err.message || 'تولید داده ناموفق بود'
      setError(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const statCards = [
    {
      title: 'کل بیماران',
      value: stats.total_patients,
      icon: <PeopleIcon sx={{ fontSize: 50 }} />,
      color: '#1976d2',
      bgColor: '#e3f2fd',
    },
    {
      title: 'بیماران مبتلا به سرطان',
      value: stats.cancer_patients,
      icon: <HospitalIcon sx={{ fontSize: 50 }} />,
      color: '#d32f2f',
      bgColor: '#ffebee',
    },
    {
      title: 'افراد سالم',
      value: stats.normal_patients,
      icon: <PeopleIcon sx={{ fontSize: 50 }} />,
      color: '#388e3c',
      bgColor: '#e8f5e9',
    },
    {
      title: 'مجموعه‌داده‌ها',
      value: stats.total_datasets,
      icon: <ScienceIcon sx={{ fontSize: 50 }} />,
      color: '#7b1fa2',
      bgColor: '#f3e5f5',
    },
    {
      title: 'مدل‌های یادگیری ماشین',
      value: stats.total_models,
      icon: <PsychologyIcon sx={{ fontSize: 50 }} />,
      color: '#f57c00',
      bgColor: '#fff3e0',
    },
    {
      title: 'سرویس‌های تصمیم‌یار بالینی',
      value: stats.total_cds_services,
      icon: <HospitalIcon sx={{ fontSize: 50 }} />,
      color: '#0288d1',
      bgColor: '#e1f5fe',
    },
  ]

  const getRiskColor = (level: string) => {
    switch (level) {
      case 'high': return '#d32f2f'
      case 'medium': return '#f57c00'
      case 'low': return '#388e3c'
      default: return '#757575'
    }
  }

  const getRiskIcon = (level: string) => {
    switch (level) {
      case 'high': return <ErrorIcon sx={{ color: getRiskColor(level) }} />
      case 'medium': return <WarningIcon sx={{ color: getRiskColor(level) }} />
      case 'low': return <CheckCircleIcon sx={{ color: getRiskColor(level) }} />
      default: return null
    }
  }

  // Show minimal loading only if stats aren't loaded yet
  if (loading && stats.total_patients === 0 && stats.total_datasets === 0) {
    return (
      <Box 
        display="flex" 
        flexDirection="column"
        justifyContent="center" 
        alignItems="center" 
        minHeight="60vh"
        gap={2}
      >
        <CircularProgress size={60} />
        <Typography variant="h6" color="textSecondary">
          در حال بارگذاری داشبورد...
        </Typography>
      </Box>
    )
  }

  return (
    <Box sx={{ p: 3 }}>
      {/* Header */}
      <Box 
        display="flex" 
        justifyContent="space-between" 
        alignItems="center" 
        mb={4}
      >
        <Typography variant="h4" fontWeight="bold">
          داشبورد مدیریت سرطان مری
        </Typography>
        <Button
          variant="contained"
          startIcon={<RefreshIcon />}
          onClick={fetchDashboardData}
          disabled={loading}
          sx={{ minWidth: 150 }}
        >
          {loading ? 'در حال بارگذاری...' : 'به‌روزرسانی'}
        </Button>
      </Box>

      {/* Error Alert */}
      {error && (
        <Alert 
          severity="error" 
          sx={{ mb: 3 }} 
          onClose={() => setError(null)}
        >
          {error}
        </Alert>
      )}

      {/* Statistics Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {statCards.map((card, index) => (
          <Grid item xs={12} sm={6} md={4} key={index}>
            <Card
              sx={{
                height: '100%',
                transition: 'transform 0.2s, box-shadow 0.2s',
                '&:hover': {
                  transform: 'translateY(-4px)',
                  boxShadow: 4,
                },
              }}
            >
              <CardContent>
                <Box display="flex" justifyContent="space-between" alignItems="flex-start">
                  <Box>
                    <Typography 
                      variant="body2" 
                      color="textSecondary" 
                      gutterBottom
                      sx={{ fontSize: '0.875rem', fontWeight: 500 }}
                    >
                      {card.title}
                    </Typography>
                    <Typography 
                      variant="h3" 
                      fontWeight="bold"
                      sx={{ 
                        color: card.color,
                        mt: 1,
                      }}
                    >
                      {card.value.toLocaleString('fa-IR')}
                    </Typography>
                  </Box>
                  <Box
                    sx={{
                      backgroundColor: card.bgColor,
                      borderRadius: '50%',
                      p: 1.5,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    <Box sx={{ color: card.color }}>
                      {card.icon}
                    </Box>
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      <Alert severity="info" sx={{ mb: 3 }}>
        امتیاز خطر، مرحله‌بندی سرطان، شاخص‌های ژنتیکی و تصویربرداری و روند پیشرفت بیماری از روی شناسه بیمار برآورد نمی‌شوند. این موارد فقط زمانی نمایش داده می‌شوند که از سرویس‌های معتبر بالینی یا پرونده‌های بازبینی‌شده بیمار دریافت شوند.
      </Alert>

      {/* Cancer Progression Analysis */}
      {loadingAnalysis && patientAnalysis.length === 0 ? (
        <Box display="flex" justifyContent="center" p={4}>
          <CircularProgress size={40} />
        </Box>
      ) : patientAnalysis.length > 0 && (
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight="bold">
                  Cancer Progression Path
                </Typography>
                {selectedPatient && (
                  <Box sx={{ mt: 3 }}>
                    <Stepper activeStep={selectedPatient.progression_path.length - 1} orientation="vertical">
                      {selectedPatient.progression_path.map((step, index) => (
                        <Step key={index}>
                          <StepLabel>
                            <Typography variant="subtitle1" fontWeight="bold">
                              {step.stage}
                            </Typography>
                            <Typography variant="body2" color="textSecondary">
                              {step.date}
                            </Typography>
                            <Typography variant="body2" sx={{ mt: 1 }}>
                              {step.description}
                            </Typography>
                          </StepLabel>
                        </Step>
                      ))}
                    </Stepper>
                  </Box>
                )}
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight="bold">
                  Patient Risk Indicators
                </Typography>
                {selectedPatient && (
                  <Box sx={{ mt: 3 }}>
                    <Box sx={{ mb: 3 }}>
                      <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                        <Typography variant="body1" fontWeight="medium">
                          Overall Risk Score
                        </Typography>
                        <Chip 
                          label={`${selectedPatient.risk_score}%`}
                          color={selectedPatient.risk_score > 70 ? 'error' : selectedPatient.risk_score > 40 ? 'warning' : 'success'}
                        />
                      </Box>
                      <LinearProgress 
                        variant="determinate" 
                        value={selectedPatient.risk_score} 
                        sx={{ height: 8, borderRadius: 4 }}
                        color={selectedPatient.risk_score > 70 ? 'error' : selectedPatient.risk_score > 40 ? 'warning' : 'success'}
                      />
                    </Box>

                    <Divider sx={{ my: 2 }} />

                    {/* Genetic Indicators */}
                    <Box sx={{ mb: 2 }}>
                      <Box display="flex" alignItems="center" gap={1} mb={1}>
                        {getRiskIcon(selectedPatient.indicators.genetic.risk_level)}
                        <Typography variant="subtitle2" fontWeight="bold">
                          Genetic Analysis
                        </Typography>
                        <Chip 
                          label={selectedPatient.indicators.genetic.risk_level.toUpperCase()}
                          size="small"
                          sx={{ 
                            backgroundColor: getRiskColor(selectedPatient.indicators.genetic.risk_level),
                            color: 'white',
                            ml: 'auto',
                          }}
                        />
                      </Box>
                      <Typography variant="body2" color="textSecondary" sx={{ pl: 4 }}>
                        Mutations: {selectedPatient.indicators.genetic.mutations} | 
                        PD-L1: {selectedPatient.indicators.genetic.pdl1_status} | 
                        MSI: {selectedPatient.indicators.genetic.msi_status}
                      </Typography>
                    </Box>

                    {/* Clinical Indicators */}
                    <Box sx={{ mb: 2 }}>
                      <Box display="flex" alignItems="center" gap={1} mb={1}>
                        {getRiskIcon(selectedPatient.indicators.clinical.risk_level)}
                        <Typography variant="subtitle2" fontWeight="bold">
                          Clinical Staging
                        </Typography>
                        <Chip 
                          label={selectedPatient.indicators.clinical.risk_level.toUpperCase()}
                          size="small"
                          sx={{ 
                            backgroundColor: getRiskColor(selectedPatient.indicators.clinical.risk_level),
                            color: 'white',
                            ml: 'auto',
                          }}
                        />
                      </Box>
                      <Typography variant="body2" color="textSecondary" sx={{ pl: 4 }}>
                        Stage: {selectedPatient.indicators.clinical.t_stage} | 
                        N: {selectedPatient.indicators.clinical.n_stage} | 
                        M: {selectedPatient.indicators.clinical.m_stage} | 
                        Tumor: {selectedPatient.indicators.clinical.tumor_length} cm
                      </Typography>
                    </Box>

                    {/* Imaging Indicators */}
                    <Box>
                      <Box display="flex" alignItems="center" gap={1} mb={1}>
                        {getRiskIcon(selectedPatient.indicators.imaging.risk_level)}
                        <Typography variant="subtitle2" fontWeight="bold">
                          MRI Interpretation
                        </Typography>
                        <Chip 
                          label={selectedPatient.indicators.imaging.risk_level.toUpperCase()}
                          size="small"
                          sx={{ 
                            backgroundColor: getRiskColor(selectedPatient.indicators.imaging.risk_level),
                            color: 'white',
                            ml: 'auto',
                          }}
                        />
                      </Box>
                      <Typography variant="body2" color="textSecondary" sx={{ pl: 4, mb: 1 }}>
                        Findings: {selectedPatient.indicators.imaging.findings}
                      </Typography>
                      <Typography variant="body2" color="textSecondary" sx={{ pl: 4 }}>
                        Impression: {selectedPatient.indicators.imaging.impression} | 
                        Tumor: {selectedPatient.indicators.imaging.tumor_length} cm | 
                        Lymph Nodes: {selectedPatient.indicators.imaging.lymph_nodes}
                      </Typography>
                    </Box>
                  </Box>
                )}
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Patient Analysis Table */}
      {patientAnalysis.length > 0 && (
        <Card sx={{ mb: 4 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom fontWeight="bold">
              Patient Analysis & Cancer Indicators
            </Typography>
            <TableContainer component={Paper} sx={{ mt: 2 }}>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell><strong>Patient ID</strong></TableCell>
                    <TableCell><strong>Age</strong></TableCell>
                    <TableCell><strong>Gender</strong></TableCell>
                    <TableCell><strong>Cancer Type</strong></TableCell>
                    <TableCell><strong>Risk Score</strong></TableCell>
                    <TableCell><strong>Genetic</strong></TableCell>
                    <TableCell><strong>Clinical</strong></TableCell>
                    <TableCell><strong>Imaging</strong></TableCell>
                    <TableCell><strong>Action</strong></TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {patientAnalysis.map((patient) => (
                    <TableRow
                      key={patient.patient_id}
                      sx={{
                        cursor: 'pointer',
                        '&:hover': { backgroundColor: '#f5f5f5' },
                        backgroundColor: selectedPatient?.patient_id === patient.patient_id ? '#e3f2fd' : 'inherit',
                      }}
                      onClick={() => setSelectedPatient(patient)}
                      role="button"
                      tabIndex={0}
                      aria-label={`Select patient ${patient.patient_id} to view details`}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' || e.key === ' ') {
                          e.preventDefault()
                          setSelectedPatient(patient)
                        }
                      }}
                    >
                      <TableCell>{patient.patient_id}</TableCell>
                      <TableCell>{patient.age}</TableCell>
                      <TableCell>{patient.gender}</TableCell>
                      <TableCell>{patient.cancer_type || 'N/A'}</TableCell>
                      <TableCell>
                        <Chip 
                          label={`${patient.risk_score}%`}
                          size="small"
                          color={patient.risk_score > 70 ? 'error' : patient.risk_score > 40 ? 'warning' : 'success'}
                        />
                      </TableCell>
                      <TableCell>
                        <Chip 
                          label={patient.indicators.genetic.risk_level}
                          size="small"
                          sx={{ 
                            backgroundColor: getRiskColor(patient.indicators.genetic.risk_level),
                            color: 'white',
                          }}
                        />
                      </TableCell>
                      <TableCell>
                        <Chip 
                          label={patient.indicators.clinical.risk_level}
                          size="small"
                          sx={{ 
                            backgroundColor: getRiskColor(patient.indicators.clinical.risk_level),
                            color: 'white',
                          }}
                        />
                      </TableCell>
                      <TableCell>
                        <Chip 
                          label={patient.indicators.imaging.risk_level}
                          size="small"
                          sx={{ 
                            backgroundColor: getRiskColor(patient.indicators.imaging.risk_level),
                            color: 'white',
                          }}
                        />
                      </TableCell>
                      <TableCell>
                        <Button 
                          size="small" 
                          variant="outlined"
                          onClick={(e) => {
                            e.stopPropagation()
                            setSelectedPatient(patient)
                          }}
                        >
                          View Details
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      )}

      {/* Summary Section */}
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom fontWeight="bold">
            خلاصه سامانه
          </Typography>
          <Grid container spacing={2} sx={{ mt: 1 }}>
            <Grid item xs={12} md={4}>
              <Box sx={{ p: 2, bgcolor: '#f5f5f5', borderRadius: 2 }}>
                <Typography variant="body2" color="textSecondary">
                  درصد بیماران مبتلا به سرطان
                </Typography>
                <Typography variant="h5" fontWeight="bold" sx={{ mt: 1 }}>
                  {stats.total_patients > 0
                    ? ((stats.cancer_patients / stats.total_patients) * 100).toLocaleString('fa-IR', { maximumFractionDigits: 1 })
                    : '۰'}٪
                </Typography>
              </Box>
            </Grid>
            <Grid item xs={12} md={4}>
              <Box sx={{ p: 2, bgcolor: '#f5f5f5', borderRadius: 2 }}>
                <Typography variant="body2" color="textSecondary">
                  وضعیت سامانه
                </Typography>
                <Box sx={{ mt: 1 }}>
                  <Chip
                    label={stats.total_patients > 0 ? 'فعال' : 'بدون داده'}
                    color={stats.total_patients > 0 ? 'success' : 'default'}
                    size="small"
                  />
                </Box>
              </Box>
            </Grid>
            <Grid item xs={12} md={4}>
              <Box sx={{ p: 2, bgcolor: '#f5f5f5', borderRadius: 2 }}>
                <Typography variant="body2" color="textSecondary">
                  آخرین به‌روزرسانی
                </Typography>
                <Typography variant="body1" sx={{ mt: 1 }}>
                  {new Date().toLocaleString('fa-IR')}
                </Typography>
              </Box>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Empty State */}
      {stats.total_patients === 0 && !loading && !error && (
        <Card sx={{ mt: 4 }}>
          <CardContent>
            <Box 
              display="flex" 
              flexDirection="column"
              alignItems="center"
              justifyContent="center"
              sx={{ py: 6 }}
            >
              <PeopleIcon sx={{ fontSize: 80, color: 'text.secondary', mb: 2 }} />
              <Typography variant="h5" gutterBottom>
                داده‌ای موجود نیست
              </Typography>
              <Typography variant="body1" color="textSecondary" align="center" sx={{ mb: 3 }}>
                برای دیدن آمار، ابتدا داده بیماران را تولید کنید.
              </Typography>
              <Button
                variant="contained"
                startIcon={<ScienceIcon />}
                onClick={handleGenerateData}
                disabled={loading}
                sx={{ mr: 2 }}
              >
                {loading ? 'در حال تولید...' : 'تولید داده آزمایشی'}
              </Button>
            </Box>
          </CardContent>
        </Card>
      )}
    </Box>
  )
}
