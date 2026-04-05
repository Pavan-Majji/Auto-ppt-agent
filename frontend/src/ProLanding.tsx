import React from 'react';
import { Box, Container, Grid, Paper, Typography, Button, TextField, Stack, Slider, Card, CardMedia, CardContent, Chip } from '@mui/material';
import { AutoAwesome, Download, Speed, Palette } from '@mui/icons-material';

interface ProSlideCardProps {
  icon: React.ReactNode;
  title: string;
  description: string;
}

const ProSlideCard: React.FC<ProSlideCardProps> = ({ icon, title, description }) => (
  <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column', transition: 'all 0.3s ease', '&:hover': { transform: 'translateY(-8px)', boxShadow: 4 } }}>
    <CardContent sx={{ flexGrow: 1 }}>
      <Box sx={{ mb: 2, color: 'primary.main', fontSize: 40 }}>
        {icon}
      </Box>
      <Typography variant="h6" component="h2" gutterBottom>
        {title}
      </Typography>
      <Typography variant="body2" color="text.secondary">
        {description}
      </Typography>
    </CardContent>
  </Card>
);

export const ProLanding: React.FC = () => {
  return (
    <Box>
      {/* Hero Section */}
      <Box
        sx={{
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          color: 'white',
          py: 12,
          mb: 6,
          textAlign: 'center',
        }}
      >
        <Container maxWidth="lg">
          <Box sx={{ display: 'flex', justifyContent: 'center', mb: 2 }}>
            <AutoAwesome sx={{ fontSize: 60 }} />
          </Box>
          <Typography variant="h2" component="h1" gutterBottom sx={{ fontWeight: 'bold' }}>
            Auto-PPT Agent
          </Typography>
          <Typography variant="h5" sx={{ mb: 4, opacity: 0.9 }}>
            Generate stunning presentations instantly with AI
          </Typography>
          <Button
            variant="contained"
            size="large"
            sx={{ bgcolor: 'white', color: 'primary.main', '&:hover': { bgcolor: '#f0f0f0' }, fontWeight: 'bold' }}
          >
            Get Started
          </Button>
        </Container>
      </Box>

      {/* Features */}
      <Container maxWidth="lg" sx={{ mb: 8 }}>
        <Typography variant="h3" component="h2" gutterBottom sx={{ mb: 4, textAlign: 'center' }}>
          Powerful Features
        </Typography>
        <Grid container spacing={3}>
          <Grid item xs={12} sm={6} md={4}>
            <ProSlideCard
              icon={<AutoAwesome />}
              title="AI-Powered Content"
              description="Intelligent content generation with LLMs for rich, professional slide text"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={4}>
            <ProSlideCard
              icon={<Palette />}
              title="Beautiful Designs"
              description="6 professional templates with auto-selected design for your topic"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={4}>
            <ProSlideCard
              icon={<Speed />}
              title="Lightning Fast"
              description="Generate complete presentations in seconds with AI image generation"
            />
          </Grid>
        </Grid>
      </Container>
    </Box>
  );
};