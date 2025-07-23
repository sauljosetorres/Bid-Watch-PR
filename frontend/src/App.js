import React, { useState } from 'react';
import {
  Container,
  Typography,
  Paper,
  Box,
  Button,
  LinearProgress,
  Alert,
  Grid,
  Card,
  CardContent,
  Chip,
  Divider
} from '@mui/material';
import {
  CloudUpload as UploadIcon,
  Description as DocumentIcon,
  AutoAwesome as AIIcon,
  CheckCircle as SuccessIcon
} from '@mui/icons-material';
import DocumentUploader from './components/DocumentUploader';
import ResponseGenerator from './components/ResponseGenerator';
import ResponseViewer from './components/ResponseViewer';

// API Configuration - Update with your actual API Gateway URL
const API_BASE_URL = 'https://your-api-gateway-url.execute-api.us-east-1.amazonaws.com/dev';

function App() {
  const [currentStep, setCurrentStep] = useState(1);
  const [documentId, setDocumentId] = useState(null);
  const [documentAnalysis, setDocumentAnalysis] = useState(null);
  const [generatedResponses, setGeneratedResponses] = useState({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleDocumentUpload = async (file) => {
    setLoading(true);
    setError(null);
    
    try {
      // Convert file to base64
      const base64 = await new Promise((resolve) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result.split(',')[1]);
        reader.readAsDataURL(file);
      });

      const response = await fetch(`${API_BASE_URL}/documents/upload`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/pdf',
        },
        body: base64
      });

      const result = await response.json();
      
      if (response.ok) {
        setDocumentId(result.documentId);
        setCurrentStep(2);
        
        // Poll for analysis completion
        pollForAnalysis(result.documentId);
      } else {
        throw new Error(result.error || 'Upload failed');
      }
    } catch (err) {
      setError(`Upload failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const pollForAnalysis = async (docId) => {
    // Simulate polling for analysis completion
    // In a real implementation, you'd check DynamoDB or have a status endpoint
    setTimeout(() => {
      setDocumentAnalysis({
        requirements: ['Technical approach required', 'Past performance examples needed'],
        deadline: '2025-02-15',
        evaluationCriteria: ['Technical merit', 'Cost effectiveness', 'Past performance']
      });
      setCurrentStep(3);
    }, 3000);
  };

  const handleResponseGeneration = async (sectionType, customPrompt = '') => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`${API_BASE_URL}/responses/generate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          documentId,
          sectionType,
          customPrompt
        })
      });

      const result = await response.json();
      
      if (response.ok) {
        setGeneratedResponses(prev => ({
          ...prev,
          [sectionType]: result.generatedContent
        }));
      } else {
        throw new Error(result.error || 'Generation failed');
      }
    } catch (err) {
      setError(`Generation failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const getStepStatus = (step) => {
    if (step < currentStep) return 'completed';
    if (step === currentStep) return 'active';
    return 'pending';
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h3" component="h1" gutterBottom align="center" color="primary">
        RFP/RFI GenAI Platform
      </Typography>
      
      <Typography variant="subtitle1" align="center" color="text.secondary" sx={{ mb: 4 }}>
        Powered by Amazon Nova & Claude 4
      </Typography>

      {/* Progress Steps */}
      <Paper sx={{ p: 2, mb: 4 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={4}>
            <Box display="flex" alignItems="center" gap={1}>
              <UploadIcon color={getStepStatus(1) === 'completed' ? 'success' : 'primary'} />
              <Typography variant="body2">
                Upload Document
              </Typography>
              {getStepStatus(1) === 'completed' && <SuccessIcon color="success" fontSize="small" />}
            </Box>
          </Grid>
          <Grid item xs={4}>
            <Box display="flex" alignItems="center" gap={1}>
              <DocumentIcon color={getStepStatus(2) === 'completed' ? 'success' : getStepStatus(2) === 'active' ? 'primary' : 'disabled'} />
              <Typography variant="body2">
                AI Analysis
              </Typography>
              {getStepStatus(2) === 'completed' && <SuccessIcon color="success" fontSize="small" />}
            </Box>
          </Grid>
          <Grid item xs={4}>
            <Box display="flex" alignItems="center" gap={1}>
              <AIIcon color={getStepStatus(3) === 'active' ? 'primary' : 'disabled'} />
              <Typography variant="body2">
                Generate Responses
              </Typography>
            </Box>
          </Grid>
        </Grid>
        {loading && <LinearProgress sx={{ mt: 2 }} />}
      </Paper>

      {/* Error Display */}
      {error && (
        <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      {/* Step 1: Document Upload */}
      {currentStep === 1 && (
        <DocumentUploader onUpload={handleDocumentUpload} loading={loading} />
      )}

      {/* Step 2: Analysis in Progress */}
      {currentStep === 2 && (
        <Paper sx={{ p: 4, textAlign: 'center' }}>
          <DocumentIcon sx={{ fontSize: 60, color: 'primary.main', mb: 2 }} />
          <Typography variant="h5" gutterBottom>
            Analyzing Document with Amazon Nova
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Extracting requirements, deadlines, and evaluation criteria...
          </Typography>
          <LinearProgress sx={{ mt: 3, maxWidth: 400, mx: 'auto' }} />
        </Paper>
      )}

      {/* Step 3: Response Generation */}
      {currentStep === 3 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Document Analysis
                </Typography>
                <Divider sx={{ mb: 2 }} />
                
                <Typography variant="subtitle2" gutterBottom>
                  Key Requirements:
                </Typography>
                {documentAnalysis?.requirements.map((req, index) => (
                  <Chip key={index} label={req} size="small" sx={{ mr: 1, mb: 1 }} />
                ))}
                
                <Typography variant="subtitle2" gutterBottom sx={{ mt: 2 }}>
                  Deadline: {documentAnalysis?.deadline}
                </Typography>
                
                <Typography variant="subtitle2" gutterBottom sx={{ mt: 2 }}>
                  Evaluation Criteria:
                </Typography>
                {documentAnalysis?.evaluationCriteria.map((criteria, index) => (
                  <Chip key={index} label={criteria} variant="outlined" size="small" sx={{ mr: 1, mb: 1 }} />
                ))}
              </CardContent>
            </Card>
          </Grid>
          
          <Grid item xs={12} md={8}>
            <ResponseGenerator 
              onGenerate={handleResponseGeneration}
              loading={loading}
              responses={generatedResponses}
            />
          </Grid>
        </Grid>
      )}

      {/* Response Viewer */}
      {Object.keys(generatedResponses).length > 0 && (
        <Box sx={{ mt: 4 }}>
          <ResponseViewer responses={generatedResponses} />
        </Box>
      )}
    </Container>
  );
}

export default App;
