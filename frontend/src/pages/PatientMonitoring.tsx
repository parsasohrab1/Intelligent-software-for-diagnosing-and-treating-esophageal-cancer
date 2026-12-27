import { useState, useEffect } from 'react'
import {
  Box,
  Typography,
  Grid,
  Card,
  CardContent,
  Chip,
  Alert,
  CircularProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Tabs,
  Tab,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Button,
} from '@mui/material'
import {
  MonitorHeart as MonitorIcon,
  LocalHospital as HospitalIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
} from '@mui/icons-material'
import api from '../services/api'

interface MonitoringParameter {
  name: string
  value: number | null
  unit: string
  normal_range: {
    min: number
    max: number
    unit: string
  }
  status: 'normal' | 'abnormal' | 'critical' | 'missing'
  last_updated: string | null
  trend: string | null
}

interface PatientMonitoring {
  patient_id: string
  patient_name: string | null
  age: number | null
  gender: string | null
  has_cancer: boolean
  monitoring_date: string
  vital_signs: MonitoringParameter[]
  lab_results: MonitoringParameter[]
  clinical_parameters: MonitoringParameter[]
  imaging_results: MonitoringParameter[]
  overall_status: 'stable' | 'monitoring_required' | 'intervention_needed' | 'critical'
  alerts: string[]
  is_sample_data?: boolean
}

export default function PatientMonitoring() {
  const [selectedPatient, setSelectedPatient] = useState<string>('')
  const [patients, setPatients] = useState<Array<{patient_id: string, name: string | null}>>([])
  const [monitoring, setMonitoring] = useState<PatientMonitoring | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [tabValue, setTabValue] = useState(0)

  useEffect(() => {
    loadPatients()
  }, [])

  useEffect(() => {
    if (selectedPatient) {
      loadMonitoring(selectedPatient)
    }
  }, [selectedPatient])

  const loadPatients = async () => {
    try {
      const response = await api.get('/patients/', {
        params: { limit: 100 }, // Reduced limit for better performance
        timeout: 60000, // 60 seconds timeout
      })
      // Handle different response formats
      let patientsData: Array<{patient_id: string, name: string | null}> = []
      if (response.data) {
        if (Array.isArray(response.data)) {
          patientsData = response.data.map((p: any) => ({
            patient_id: p.patient_id || p.id || '',
            name: p.name || p.patient_name || null
          }))
        } else if (response.data.patients && Array.isArray(response.data.patients)) {
          patientsData = response.data.patients.map((p: any) => ({
            patient_id: p.patient_id || p.id || '',
            name: p.name || p.patient_name || null
          }))
        }
      }
      setPatients(patientsData)
      if (patientsData.length > 0 && !selectedPatient) {
        setSelectedPatient(patientsData[0].patient_id)
      }
    } catch (err: any) {
      setError('بارگذاری بیماران ناموفق بود')
      console.error('Error loading patients:', err)
    }
  }

  const loadMonitoring = async (patientId: string) => {
    setLoading(true)
    setError(null)
    try {
      const response = await api.get(`/monitoring/patients/${patientId}/monitoring`, {
        timeout: 60000, // Increased to 60 seconds
      })
      
      // Handle different response structures
      let monitoringData: PatientMonitoring | null = null
      
      if (response.data) {
        if (Array.isArray(response.data)) {
          // If array, take first item
          monitoringData = response.data[0] || null
        } else if (typeof response.data === 'object') {
          monitoringData = response.data
        }
      }
      
      console.log('Patient Monitoring loaded:', monitoringData ? 'Data found' : 'No data')
      if (monitoringData) {
        console.log('Vital Signs:', monitoringData.vital_signs.length)
        console.log('Lab Results:', monitoringData.lab_results.length)
        console.log('Clinical Parameters:', monitoringData.clinical_parameters.length)
        console.log('Imaging Results:', monitoringData.imaging_results.length)
        console.log('Full monitoring data:', monitoringData)
      } else {
        console.log('No monitoring data returned from API')
        console.log('Response data:', response.data)
      }
      
      setMonitoring(monitoringData)
      
      // Check if we have any data at all
      if (monitoringData) {
        const hasAnyData = 
          monitoringData.vital_signs.length > 0 ||
          monitoringData.lab_results.length > 0 ||
          monitoringData.clinical_parameters.length > 0 ||
          monitoringData.imaging_results.length > 0
        
        if (!hasAnyData) {
          setError('داده پایشی برای این بیمار موجود نیست. پرونده بیمار وجود دارد ولی داده بالینی، آزمایش یا تصویربرداری ندارد. داده بیمار را همراه با اطلاعات پایش تولید یا وارد کنید.')
        }
      } else {
        setError('داده پایشی برای این بیمار موجود نیست. مطمئن شوید بیمار داده بالینی، آزمایش یا تصویربرداری دارد.')
      }
    } catch (err: any) {
      console.error('Error loading monitoring data:', err)
      const errorMessage = err.response?.data?.detail || err.message || 'بارگذاری داده پایش ناموفق بود. اتصال به سرور را بررسی کنید.'
      setError(errorMessage)
      setMonitoring(null)
    } finally {
      setLoading(false)
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'normal':
        return 'success'
      case 'abnormal':
        return 'warning'
      case 'critical':
        return 'error'
      default:
        return 'default'
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'normal':
        return <CheckCircleIcon color="success" />
      case 'abnormal':
        return <WarningIcon color="warning" />
      case 'critical':
        return <ErrorIcon color="error" />
      default:
        return null
    }
  }

  const renderParameterTable = (parameters: MonitoringParameter[], title: string) => {
    if (parameters.length === 0) {
      return (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>{title}</Typography>
            <Typography color="text.secondary">داده‌ای موجود نیست</Typography>
          </CardContent>
        </Card>
      )
    }

    return (
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>{title}</Typography>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell><strong>شاخص</strong></TableCell>
                  <TableCell><strong>مقدار</strong></TableCell>
                  <TableCell><strong>بازه طبیعی</strong></TableCell>
                  <TableCell><strong>وضعیت</strong></TableCell>
                  <TableCell><strong>آخرین به‌روزرسانی</strong></TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {parameters.map((param, index) => (
                  <TableRow key={index}>
                    <TableCell>{param.name}</TableCell>
                    <TableCell>
                      {param.value !== null ? (
                        <Typography variant="body1" fontWeight="bold">
                          {param.value.toFixed(2)} {param.unit}
                        </Typography>
                      ) : (
                        <Typography color="text.secondary">N/A</Typography>
                      )}
                    </TableCell>
                    <TableCell>
                      {param.normal_range.min !== undefined && param.normal_range.max !== undefined ? (
                        <Typography variant="body2" color="text.secondary">
                          {param.normal_range.min} - {param.normal_range.max} {param.normal_range.unit}
                        </Typography>
                      ) : param.normal_range.min !== undefined ? (
                        <Typography variant="body2" color="text.secondary">
                          &gt; {param.normal_range.min} {param.normal_range.unit}
                        </Typography>
                      ) : param.normal_range.max !== undefined ? (
                        <Typography variant="body2" color="text.secondary">
                          &lt; {param.normal_range.max} {param.normal_range.unit}
                        </Typography>
                      ) : (
                        <Typography variant="body2" color="text.secondary">
                          {param.normal_range.note || 'مرجع را ببینید'}
                        </Typography>
                      )}
                    </TableCell>
                    <TableCell>
                      <Chip
                        icon={getStatusIcon(param.status)}
                        label={param.status.toUpperCase()}
                        color={getStatusColor(param.status) as any}
                        size="small"
                      />
                    </TableCell>
                    <TableCell>
                      {param.last_updated ? (
                        <Typography variant="body2">
                          {new Date(param.last_updated).toLocaleDateString()}
                        </Typography>
                      ) : (
                        <Typography color="text.secondary">N/A</Typography>
                      )}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>
    )
  }

  if (loading && !monitoring) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    )
  }

  return (
    <Box p={3}>
      <Box mb={4}>
        <Typography variant="h4" gutterBottom>
          <MonitorIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
          داشبورد پایش بیماران
        </Typography>
        <Typography variant="body1" color="text.secondary">
          پایش علائم حیاتی، نتایج آزمایش، شاخص‌های بالینی و داده‌های تصویربرداری همراه با بازه طبیعی
        </Typography>
      </Box>

      {/* Patient Selection */}
      <Box mb={3}>
        <FormControl fullWidth sx={{ maxWidth: 400 }}>
          <InputLabel>انتخاب بیمار</InputLabel>
          <Select
            value={selectedPatient}
            onChange={(e) => setSelectedPatient(e.target.value)}
            label="انتخاب بیمار"
          >
            {patients.map((patient) => (
              <MenuItem key={patient.patient_id} value={patient.patient_id}>
                {patient.patient_id} - {patient.name || 'Unknown'}
              </MenuItem>
            ))}
          </Select>
        </FormControl>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {monitoring && (
        <>
          {/* Sample Data Warning */}
          {monitoring.is_sample_data && (
            <Alert severity="info" sx={{ mb: 3 }}>
              <Typography variant="body2">
                <strong>توجه:</strong> این داده نمونه و نمایشی است. برای این بیمار داده پایش واقعی در پایگاه داده نیست. برای دیدن داده واقعی، اطلاعات بالینی، آزمایش و تصویربرداری را تولید یا وارد کنید.
              </Typography>
            </Alert>
          )}
          
          {/* Overall Status */}
          <Box mb={3}>
            <Card>
              <CardContent>
                <Grid container spacing={2} alignItems="center">
                  <Grid item xs={12} md={6}>
                    <Typography variant="h6" gutterBottom>
                      بیمار: {monitoring.patient_name || monitoring.patient_id}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      سن: {monitoring.age || 'N/A'} | Gender: {monitoring.gender || 'N/A'} | 
                      Cancer Status: {monitoring.has_cancer ? 'Yes' : 'No'}
                    </Typography>
                  </Grid>
                  <Grid item xs={12} md={6}>
                    <Box display="flex" justifyContent="flex-end" alignItems="center" gap={2}>
                      <Typography variant="body1">
                        وضعیت کلی:
                      </Typography>
                      <Chip
                        icon={getStatusIcon(monitoring.overall_status)}
                        label={monitoring.overall_status.replace('_', ' ').toUpperCase()}
                        color={getStatusColor(monitoring.overall_status) as any}
                        size="medium"
                      />
                    </Box>
                  </Grid>
                </Grid>
              </CardContent>
            </Card>
          </Box>

          {/* Alerts */}
          {monitoring.alerts.length > 0 && (
            <Box mb={3}>
              <Alert severity={monitoring.overall_status === 'critical' ? 'error' : 'warning'}>
                <Typography variant="h6" gutterBottom>هشدارها</Typography>
                <ul style={{ margin: 0, paddingLeft: 20 }}>
                  {monitoring.alerts.map((alert, index) => (
                    <li key={index}>{alert}</li>
                  ))}
                </ul>
              </Alert>
            </Box>
          )}

          {/* Tabs for different parameter categories */}
          <Box mb={3}>
            <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)}>
              <Tab label="علائم حیاتی" />
              <Tab label="نتایج آزمایش" />
              <Tab label="شاخص‌های بالینی" />
              <Tab label="نتایج تصویربرداری" />
            </Tabs>
          </Box>

          {/* Tab Content */}
          <Box>
            {tabValue === 0 && renderParameterTable(monitoring.vital_signs, 'علائم حیاتی')}
            {tabValue === 1 && renderParameterTable(monitoring.lab_results, 'نتایج آزمایشگاهی')}
            {tabValue === 2 && renderParameterTable(monitoring.clinical_parameters, 'شاخص‌های بالینی')}
            {tabValue === 3 && renderParameterTable(monitoring.imaging_results, 'نتایج تصویربرداری')}
          </Box>
        </>
      )}

      {!monitoring && !loading && (
        <Paper sx={{ p: 4, textAlign: 'center' }}>
          <MonitorIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
          <Typography variant="h6" color="text.secondary" gutterBottom>
            داده پایشی موجود نیست
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1, mb: 3 }}>
            {selectedPatient 
              ? 'این بیمار داده پایشی ندارد. برای مشاهده، مطمئن شوید بیمار این موارد را دارد:'
              : 'برای دیدن داده پایش، یک بیمار انتخاب کنید'}
          </Typography>
          {selectedPatient && (
            <Box sx={{ textAlign: 'left', maxWidth: 600, mx: 'auto' }}>
              <Typography variant="body2" color="text.secondary" component="div">
                <ul style={{ margin: 0, paddingLeft: 20 }}>
                  <li>داده بالینی (علائم حیاتی، فشار خون، ضربان قلب و غیره)</li>
                  <li>نتایج آزمایش (آزمایش خون، کلسترول، LDL، HDL و غیره)</li>
                  <li>داده تصویربرداری (MRI، سی‌تی‌اسکن و غیره)</li>
                </ul>
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
                برای تولید یا وارد کردن داده بیمار همراه با اطلاعات پایش، به صفحه «داده‌های بیماران» بروید.
              </Typography>
            </Box>
          )}
        </Paper>
      )}
    </Box>
  )
}

