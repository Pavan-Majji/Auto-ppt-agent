import React, { useState } from 'react';
import { ThemeProvider, createTheme, alpha } from '@mui/material/styles';
import { Container, Paper, TextField, Button, Typography, Box, LinearProgress, Alert, Card, CardContent, CssBaseline, Grid, MenuItem, Select, FormControl, InputLabel, Chip } from '@mui/material';
import { AutoAwesome, Download, Slideshow, ColorLens, TextSnippet, Info } from '@mui/icons-material';
import axios from 'axios';

const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#9c27b0', // Gamma-like rich purple
      light: '#ba68c8',
      dark: '#7b1fa2',
    },
    secondary: {
      main: '#03a9f4',
    },
    background: {
      default: '#0f1015',
      paper: 'rgba(20, 21, 28, 0.7)',
    },
    text: {
      primary: '#ffffff',
      secondary: '#aab4be',
    }
  },
  typography: {
    fontFamily: '"Inter", "Roboto", "Helvetica", "Arial", sans-serif',
    h3: {
      fontWeight: 800,
      letterSpacing: '-0.02em',
      background: 'linear-gradient(45deg, #ba68c8, #03a9f4)',
      WebkitBackgroundClip: 'text',
      WebkitTextFillColor: 'transparent',
    },
    h4: {
      fontWeight: 700,
      letterSpacing: '-0.01em',
    },
    button: {
      fontWeight: 600,
      textTransform: 'none',
    }
  },
  shape: {
    borderRadius: 16,
  },
  components: {
    MuiPaper: {
      styleOverrides: {
        root: {
          backdropFilter: 'blur(12px)',
          border: '1px solid rgba(255, 255, 255, 0.08)',
          boxShadow: '0 8px 32px 0 rgba(0, 0, 0, 0.3)',
        }
      }
    },
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 30,
          padding: '12px 28px',
          transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
          '&:hover': {
            transform: 'translateY(-2px)',
            boxShadow: '0 8px 24px rgba(156, 39, 176, 0.4)',
          }
        },
        containedPrimary: {
          background: 'linear-gradient(45deg, #9c27b0, #673ab7)',
        }
      }
    },
    MuiTextField: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-root': {
            backgroundColor: 'rgba(255, 255, 255, 0.03)',
            transition: 'all 0.3s ease',
            '&:hover': {
              backgroundColor: 'rgba(255, 255, 255, 0.05)',
            },
            '&.Mui-focused': {
              backgroundColor: 'rgba(255, 255, 255, 0.08)',
              boxShadow: '0 0 0 2px rgba(156, 39, 176, 0.2)',
            }
          }
        }
      }
    }
  }
});

interface PresentationResult {
  success: boolean;
  output_path: string;
  num_slides: number;
  template: string;
  duration_s: number;
  errors: string[];
}

const TEMPLATES = [
  { value: 'auto', label: '✨ Auto-Select (AI Magic)' },
  { value: 'modern_minimal', label: 'Clean Edge (Minimal)' },
  { value: 'startup_pitch', label: 'Startup Energy' },
  { value: 'dark_tech', label: 'Dark Tech (Cyber)' },
  { value: 'corporate_professional', label: 'Executive Gold' },
  { value: 'education_visual', label: 'Education Fresh' },
];

function App() {
  const [prompt, setPrompt] = useState('Create a highly visual, 7-slide deck on Large Language Models for a tech audience');
  const [numSlides, setNumSlides] = useState(7);
  const [template, setTemplate] = useState('auto');
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState<PresentationResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const simulateProgress = () => {
    setProgress(0);
    const interval = setInterval(() => {
      setProgress((old) => {
        if (old >= 90) {
          clearInterval(interval);
          return 90;
        }
        return old + Math.random() * 10;
      });
    }, 500);
    return interval;
  };

  const handleGenerate = async () => {
    setLoading(true);
    setError(null);
    setResult(null);
    const progressInterval = simulateProgress();

    try {
      const response = await axios.post('/generate', {
        prompt,
        num_slides: numSlides,
        template: template === 'auto' ? null : template,
        enrich_content: true
      });

      clearInterval(progressInterval);
      setProgress(100);
      setTimeout(() => setResult(response.data), 400);
    } catch (err: any) {
      clearInterval(progressInterval);
      setError(err.response?.data?.detail || 'An error occurred while generating slides.');
    } finally {
      setTimeout(() => setLoading(false), 500);
    }
  };

  const handleDownload = async () => {
    if (result) {
      try {
        // Normalize paths to forward slashes before splitting to handle Windows paths gracefully
        const normalizedPath = result.output_path.replace(/\\/g, '/');
        const filename = normalizedPath.split('/').pop() || 'presentation.pptx';

        const response = await axios.get(`/download/${filename}`, {
          responseType: 'blob',
        });
        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', filename);
        document.body.appendChild(link);
        link.click();
        link.parentNode?.removeChild(link);
        window.URL.revokeObjectURL(url);
      } catch (err) {
        console.error("Download failed:", err);
        setError("Failed to download the presentation. Ensure the backend server is running.");
      }
    }
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box
        sx={{
          minHeight: '100vh',
          display: 'flex',
          alignItems: 'center',
          background: 'radial-gradient(circle at 50% 0%, #2a0845 0%, #0f1015 60%)',
          py: 6
        }}
      >
        <Container maxWidth="lg">
          <Grid container spacing={4} alignItems="center" justifyContent="center">

            {/* Header / Brand Section */}
            <Grid item xs={12} md={5}>
              <Box sx={{ pr: { md: 4 }, textAlign: { xs: 'center', md: 'left' } }}>
                <Chip
                  label="Agentic AI Powered"
                  color="primary"
                  variant="outlined"
                  sx={{ mb: 2, fontWeight: 600, borderColor: 'primary.light' }}
                  icon={<AutoAwesome fontSize="small" />}
                />
                <Typography variant="h3" component="h1" gutterBottom sx={{ lineHeight: 1.2 }}>
                  Create Stunning Decks in Seconds.
                </Typography>
                <Typography variant="h6" color="text.secondary" sx={{ mb: 4, fontWeight: 400, lineHeight: 1.6 }}>
                  Harness the power of AI to auto-generate beautiful, fully-structured presentations. Just type your ideas and let our agent do the heavy lifting.
                </Typography>
                <Box sx={{ display: 'flex', gap: 2, justifyContent: { xs: 'center', md: 'flex-start' } }}>
                  <Chip icon={<TextSnippet />} label="Rich Content (Min 5 pts)" variant="filled" sx={{ bgcolor: 'rgba(255,255,255,0.05)' }} />
                  <Chip icon={<ColorLens />} label="Pro Layouts" variant="filled" sx={{ bgcolor: 'rgba(255,255,255,0.05)' }} />
                </Box>
              </Box>
            </Grid>

            {/* Generator Card */}
            <Grid item xs={12} md={7}>
              <Paper
                elevation={0}
                sx={{
                  p: { xs: 3, sm: 5 },
                  borderRadius: 4,
                  position: 'relative',
                  overflow: 'hidden'
                }}
              >
                {/* Decorative glowing orb */}
                <Box sx={{
                  position: 'absolute', top: -100, right: -100,
                  width: 300, height: 300, borderRadius: '50%',
                  background: 'radial-gradient(circle, rgba(156, 39, 176, 0.2) 0%, rgba(0,0,0,0) 70%)',
                  zIndex: 0, pointerEvents: 'none'
                }} />

                <Box sx={{ position: 'relative', zIndex: 1 }}>
                  <Typography variant="h5" gutterBottom fontWeight="700">
                    What would you like to present?
                  </Typography>

                  <TextField
                    fullWidth
                    multiline
                    rows={4}
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    margin="normal"
                    variant="outlined"
                    placeholder="E.g., A comprehensive Q3 marketing strategy, highly visual..."
                    sx={{ mb: 3 }}
                  />

                  <Grid container spacing={2}>
                    <Grid item xs={12} sm={6}>
                      <FormControl fullWidth variant="outlined">
                        <InputLabel>Visual Theme</InputLabel>
                        <Select
                          value={template}
                          onChange={(e) => setTemplate(e.target.value)}
                          label="Visual Theme"
                        >
                          {TEMPLATES.map(t => (
                            <MenuItem key={t.value} value={t.value}>{t.label}</MenuItem>
                          ))}
                        </Select>
                      </FormControl>
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        label="Number of Slides"
                        type="number"
                        value={numSlides}
                        onChange={(e) => setNumSlides(parseInt(e.target.value) || 7)}
                        inputProps={{ min: 3, max: 15 }}
                      />
                    </Grid>
                  </Grid>

                  <Box sx={{ mt: 4, display: 'flex', flexDirection: 'column', gap: 2 }}>
                    <Button
                      variant="contained"
                      color="primary"
                      size="large"
                      onClick={handleGenerate}
                      disabled={loading}
                      startIcon={<AutoAwesome />}
                      sx={{ py: 2, fontSize: '1.1rem' }}
                      fullWidth
                    >
                      {loading ? 'Agent Computing...' : 'Generate Magic'}
                    </Button>

                    {loading && (
                      <Box sx={{ width: '100%' }}>
                        <Typography variant="caption" color="text.secondary" sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                          <span>Structuring content, selecting layouts...</span>
                          <span>{Math.round(progress)}%</span>
                        </Typography>
                        <LinearProgress variant="determinate" value={progress} color="secondary" sx={{ height: 6, borderRadius: 3 }} />
                      </Box>
                    )}

                    {error && (
                      <Alert severity="error" sx={{ borderRadius: 2, bgcolor: 'rgba(211, 47, 47, 0.1)', color: '#ffb4ab' }}>
                        {error}
                      </Alert>
                    )}
                  </Box>
                </Box>
              </Paper>

              {/* Success Result Component */}
              {result && result.success && (
                <Card
                  sx={{
                    mt: 3,
                    borderRadius: 4,
                    background: 'linear-gradient(to right, rgba(76, 175, 80, 0.1), rgba(0,0,0,0))',
                    border: '1px solid rgba(76, 175, 80, 0.3)',
                    animation: 'fadeIn 0.5s ease-out'
                  }}
                >
                  <CardContent sx={{ p: 4, display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 2 }}>
                    <Box>
                      <Typography variant="h6" sx={{ color: '#81c784', fontWeight: 600, display: 'flex', alignItems: 'center', gap: 1 }}>
                        <Slideshow /> Ready for Stage
                      </Typography>
                      <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                        Generated <b>{result.num_slides}</b> rich slides using <b>{result.template}</b> theme in {result.duration_s.toFixed(1)}s.
                      </Typography>
                    </Box>
                    <Button
                      variant="contained"
                      sx={{
                        bgcolor: '#81c784',
                        color: '#000',
                        '&:hover': { bgcolor: '#66bb6a' },
                        borderRadius: 30, px: 3
                      }}
                      startIcon={<Download />}
                      onClick={handleDownload}
                    >
                      Download .PPTX
                    </Button>
                  </CardContent>
                </Card>
              )}
            </Grid>

          </Grid>
        </Container>
      </Box>
    </ThemeProvider>
  );
}

export default App;