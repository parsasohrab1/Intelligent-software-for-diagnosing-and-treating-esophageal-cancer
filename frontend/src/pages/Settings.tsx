import { Box, Typography, Card, CardContent, TextField, Button } from '@mui/material'

export default function Settings() {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        تنظیمات
      </Typography>

      <Card sx={{ mt: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            پیکربندی API
          </Typography>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 2 }}>
            <TextField label="نشانی پایه API" defaultValue="http://localhost:8000" />
            <Button variant="contained">ذخیره تنظیمات</Button>
          </Box>
        </CardContent>
      </Card>
    </Box>
  )
}

