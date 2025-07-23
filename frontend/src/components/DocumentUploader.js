import React, { useCallback } from 'react';
import {
  Paper,
  Typography,
  Box,
  Button,
  Alert
} from '@mui/material';
import {
  CloudUpload as UploadIcon,
  Description as DocumentIcon
} from '@mui/icons-material';

const DocumentUploader = ({ onUpload, loading }) => {
  const handleFileSelect = useCallback((event) => {
    const file = event.target.files[0];
    if (file) {
      // Validate file type
      if (file.type !== 'application/pdf') {
        alert('Please select a PDF file');
        return;
      }
      
      // Validate file size (max 10MB)
      if (file.size > 10 * 1024 * 1024) {
        alert('File size must be less than 10MB');
        return;
      }
      
      onUpload(file);
    }
  }, [onUpload]);

  return (
    <Paper 
      sx={{ 
        p: 6, 
        textAlign: 'center',
        border: '2px dashed',
        borderColor: 'primary.main',
        backgroundColor: 'primary.50'
      }}
    >
      <DocumentIcon sx={{ fontSize: 80, color: 'primary.main', mb: 2 }} />
      
      <Typography variant="h5" gutterBottom>
        Upload RFP/RFI Document
      </Typography>
      
      <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
        Upload your RFP or RFI document to begin AI-powered analysis and response generation
      </Typography>
      
      <Alert severity="info" sx={{ mb: 3, maxWidth: 500, mx: 'auto' }}>
        Supported formats: PDF (max 10MB)
      </Alert>
      
      <input
        accept="application/pdf"
        style={{ display: 'none' }}
        id="file-upload"
        type="file"
        onChange={handleFileSelect}
        disabled={loading}
      />
      
      <label htmlFor="file-upload">
        <Button
          variant="contained"
          component="span"
          size="large"
          startIcon={<UploadIcon />}
          disabled={loading}
          sx={{ px: 4, py: 1.5 }}
        >
          {loading ? 'Uploading...' : 'Select Document'}
        </Button>
      </label>
      
      <Typography variant="caption" display="block" sx={{ mt: 2, color: 'text.secondary' }}>
        Your document will be processed using Amazon Nova for intelligent analysis
      </Typography>
    </Paper>
  );
};

export default DocumentUploader;
