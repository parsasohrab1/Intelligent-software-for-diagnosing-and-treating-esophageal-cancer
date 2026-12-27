import { useState, useEffect } from 'react'
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Alert,
  CircularProgress,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Tabs,
  Tab,
  List,
  ListItem,
  ListItemText,
} from '@mui/material'
import SecurityIcon from '@mui/icons-material/Security'
import GavelIcon from '@mui/icons-material/Gavel'
import AssessmentIcon from '@mui/icons-material/Assessment'
import HistoryIcon from '@mui/icons-material/History'
import api from '../services/api'

interface TabPanelProps {
  children?: React.ReactNode
  index: number
  value: number
}

function TabPanel({ children, value, index }: TabPanelProps) {
  return (
    <div hidden={value !== index} role="tabpanel">
      {value === index && <Box sx={{ pt: 2 }}>{children}</Box>}
    </div>
  )
}

interface AuditLog {
  timestamp?: string
  user_id?: string
  event_type?: string
  action?: string
  resource?: string
  ip_address?: string
  [key: string]: unknown
}

export default function Compliance() {
  const [tab, setTab] = useState(0)
  const [loading, setLoading] = useState(true)
  const [complianceSummary, setComplianceSummary] = useState<Record<string, unknown> | null>(null)
  const [riskSummary, setRiskSummary] = useState<Record<string, unknown> | null>(null)
  const [qualityMetrics, setQualityMetrics] = useState<Record<string, unknown> | null>(null)
  const [changeSummary, setChangeSummary] = useState<Record<string, unknown> | null>(null)
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([])
  const [retentionPolicy, setRetentionPolicy] = useState<Record<string, unknown> | null>(null)
  const [errors, setErrors] = useState<string[]>([])

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      const errs: string[] = []

      const fetchSafe = async (
        url: string,
        setter: (d: Record<string, unknown>) => void,
        label: string
      ) => {
        try {
          const res = await api.get(url)
          setter(res.data as Record<string, unknown>)
        } catch {
          errs.push(`${label} unavailable (auth may be required)`)
        }
      }

      await Promise.all([
        fetchSafe('/compliance/regulatory/compliance-summary', (d) => setComplianceSummary(d), 'خلاصه انطباق'),
        fetchSafe('/compliance/risk/summary', (d) => setRiskSummary(d), 'خلاصه ریسک'),
        fetchSafe('/compliance/quality/metrics', (d) => setQualityMetrics(d), 'شاخص‌های کیفیت'),
        fetchSafe('/compliance/change-control/summary', (d) => setChangeSummary(d), 'کنترل تغییرات'),
        fetchSafe('/data-privacy/retention-policy', (d) => setRetentionPolicy(d), 'سیاست نگهداری داده'),
        (async () => {
          try {
            const res = await api.get('/audit/logs', { params: { limit: 50 } })
            setAuditLogs(res.data.logs || [])
          } catch {
            errs.push('گزارش‌های ممیزی در دسترس نیست (نیاز به دسترسی مدیر)')
          }
        })(),
      ])

      setErrors(errs)
      setLoading(false)
    }
    load()
  }, [])

  const renderKeyValue = (data: Record<string, unknown> | null, title: string) => {
    if (!data) return <Typography color="text.secondary">داده‌ای موجود نیست</Typography>
    return (
      <Box>
        <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
          {title}
        </Typography>
        <List dense>
          {Object.entries(data).map(([key, value]) => (
            <ListItem key={key} divider>
              <ListItemText
                primary={key.replace(/_/g, ' ')}
                secondary={
                  typeof value === 'object' && value !== null
                    ? JSON.stringify(value, null, 2)
                    : String(value)
                }
                primaryTypographyProps={{ textTransform: 'capitalize' }}
              />
            </ListItem>
          ))}
        </List>
      </Box>
    )
  }

  return (
    <Box p={3}>
      <Box display="flex" alignItems="center" mb={3}>
        <SecurityIcon sx={{ mr: 1, fontSize: 32, color: 'primary.main' }} />
        <Box>
          <Typography variant="h4">انطباق و ممیزی</Typography>
          <Typography variant="body2" color="text.secondary">
            داشبورد HIPAA/GDPR: پیگیری مقررات، مدیریت ریسک و گزارش‌های ممیزی
          </Typography>
        </Box>
      </Box>

      {errors.length > 0 && (
        <Alert severity="info" sx={{ mb: 2 }}>
          برخی بخش‌ها نیاز به ورود مدیر دارند: {errors.join('; ')}
        </Alert>
      )}

      <Paper sx={{ mb: 2 }}>
        <Tabs value={tab} onChange={(_, v) => setTab(v)} variant="scrollable" scrollButtons="auto">
          <Tab icon={<GavelIcon />} iconPosition="start" label="مقررات" />
          <Tab icon={<AssessmentIcon />} iconPosition="start" label="ریسک و کیفیت" />
          <Tab icon={<HistoryIcon />} iconPosition="start" label="گزارش‌های ممیزی" />
          <Tab icon={<SecurityIcon />} iconPosition="start" label="حریم خصوصی داده" />
        </Tabs>
      </Paper>

      {loading ? (
        <Box display="flex" justifyContent="center" py={6}>
          <CircularProgress />
        </Box>
      ) : (
        <>
          <TabPanel value={tab} index={0}>
            <Grid container spacing={2}>
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>
                    {renderKeyValue(complianceSummary, 'خلاصه انطباق با مقررات')}
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>
                    {renderKeyValue(changeSummary, 'خلاصه کنترل تغییرات')}
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </TabPanel>

          <TabPanel value={tab} index={1}>
            <Grid container spacing={2}>
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>{renderKeyValue(riskSummary, 'خلاصه مدیریت ریسک')}</CardContent>
                </Card>
              </Grid>
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>{renderKeyValue(qualityMetrics, 'شاخص‌های تضمین کیفیت')}</CardContent>
                </Card>
              </Grid>
            </Grid>
          </TabPanel>

          <TabPanel value={tab} index={2}>
            <Card>
              <CardContent>
                <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                  <Typography variant="h6">گزارش‌های ممیزی اخیر</Typography>
                  <Chip label={`${auditLogs.length} entries`} size="small" />
                </Box>
                {auditLogs.length === 0 ? (
                  <Typography color="text.secondary">
                    گزارش ممیزی موجود نیست. نقش مدیر با مجوز READ_AUDIT_LOGS لازم است.
                  </Typography>
                ) : (
                  <TableContainer>
                    <Table size="small">
                      <TableHead>
                        <TableRow>
                          <TableCell>زمان</TableCell>
                          <TableCell>کاربر</TableCell>
                          <TableCell>رویداد</TableCell>
                          <TableCell>اقدام</TableCell>
                          <TableCell>منبع</TableCell>
                        </TableRow>
                      </TableHead>
                      <TableBody>
                        {auditLogs.map((log, i) => (
                          <TableRow key={i}>
                            <TableCell>{log.timestamp || '—'}</TableCell>
                            <TableCell>{log.user_id || '—'}</TableCell>
                            <TableCell>{log.event_type || '—'}</TableCell>
                            <TableCell>{log.action || '—'}</TableCell>
                            <TableCell>{log.resource || '—'}</TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </TableContainer>
                )}
              </CardContent>
            </Card>
          </TabPanel>

          <TabPanel value={tab} index={3}>
            <Grid container spacing={2}>
              <Grid item xs={12} md={8}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      سیاست نگهداری داده مطابق HIPAA
                    </Typography>
                    {retentionPolicy ? (
                      <List dense>
                        {Object.entries(retentionPolicy).map(([key, value]) => (
                          <ListItem key={key}>
                            <ListItemText
                              primary={key.replace(/_/g, ' ')}
                              secondary={String(value)}
                              primaryTypographyProps={{ textTransform: 'capitalize' }}
                            />
                          </ListItem>
                        ))}
                      </List>
                    ) : (
                      <Typography color="text.secondary">
                        مشاهده سیاست نگهداری داده نیاز به دسترسی مدیر دارد
                      </Typography>
                    )}
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={12} md={4}>
                <Card sx={{ bgcolor: 'info.50' }}>
                  <CardContent>
                    <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
                      حقوق GDPR
                    </Typography>
                    <Typography variant="body2" paragraph>
                      بیماران حق دارند از طریق API حریم خصوصی، حذف داده‌هایشان (حق فراموش شدن) را درخواست کنند.
                    </Typography>
                    <Chip label="نگهداری ۷ ساله مطابق HIPAA" color="primary" size="small" sx={{ mr: 1 }} />
                    <Chip label="منطبق با GDPR" color="success" size="small" />
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </TabPanel>
        </>
      )}
    </Box>
  )
}
