import React, { useCallback, useState } from 'react';
import {
  Paper,
  Typography,
  Box,
  Button,
  Alert,
  LinearProgress,
  Chip
} from '@mui/material';
import {
  CloudUpload as UploadIcon,
  Description as DocumentIcon,
  CheckCircle as CheckIcon
} from '@mui/icons-material';

const DocumentUploader = ({ onUpload, loading }) => {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);

  const validateFile = (file) => {
    const errors = [];
    
    if (file.type !== 'application/pdf') {
      errors.push('Only PDF files are supported');
    }
    
    if (file.size > 10 * 1024 * 1024) {
      errors.push('File size must be less than 10MB');
    }
    
    return errors;
  };

  const handleFileSelect = useCallback((file) => {
    const errors = validateFile(file);
    
    if (errors.length > 0) {
      alert(errors.join('\n'));
      return;
    }
    
    setSelectedFile(file);
  }, []);

  const handleInputChange = (event) => {
    const file = event.target.files[0];
    if (file) {
      handleFileSelect(file);
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  };

  const handleUpload = () => {
    if (selectedFile) {
      onUpload(selectedFile);
    }
  };

  return (
    <Paper 
      sx={{ 
        p: 4, 
        textAlign: 'center',
        border: dragActive ? '2px solid #1976d2' : '2px dashed #ccc',
        borderColor: selectedFile ? '#4CAF50' : dragActive ? '#1976d2' : '#ccc',
        backgroundColor: dragActive ? '#e3f2fd' : selectedFile ? '#e8f5e8' : '#fafafa',
        transition: 'all 0.3s ease'
      }}
      onDragEnter={handleDrag}
      onDragLeave={handleDrag}
      onDragOver={handleDrag}
      onDrop={handleDrop}
    >
      {selectedFile ? (
        <CheckIcon sx={{ fontSize: 80, color: '#4CAF50', mb: 2 }} />
      ) : (
        <DocumentIcon sx={{ fontSize: 80, color: '#1976d2', mb: 2 }} />
      )}
      
      <Typography variant="h5" gutterBottom>
        {selectedFile ? 'Document Ready for Upload' : 'Upload RFP/RFI Document'}
      </Typography>
      
      {selectedFile ? (
        <Box sx={{ mb: 3 }}>
          <Chip 
            label={selectedFile.name} 
            color="success" 
            sx={{ mb: 2 }}
          />
          <Typography variant="body2" color="text.secondary">
            Size: {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
          </Typography>
        </Box>
      ) : (
        <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
          {dragActive 
            ? 'Drop your RFP document here' 
            : 'Drag and drop your RFP or RFI document here, or click to select'
          }
        </Typography>
      )}
      
      <Alert severity="info" sx={{ mb: 3, maxWidth: 500, mx: 'auto' }}>
        <strong>Direct AWS Integration:</strong> Files upload directly to S3 and trigger Amazon Nova analysis
      </Alert>
      
      {loading && (
        <Box sx={{ mb: 3 }}>
          <LinearProgress sx={{ mb: 1 }} />
          <Typography variant="body2" color="primary">
            Uploading to S3 and triggering AI analysis...
          </Typography>
        </Box>
      )}
      
      <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center', flexWrap: 'wrap' }}>
        <input
          accept="application/pdf"
          style={{ display: 'none' }}
          id="file-upload"
          type="file"
          onChange={handleInputChange}
          disabled={loading}
        />
        
        <label htmlFor="file-upload">
          <Button
            variant="outlined"
            component="span"
            startIcon={<DocumentIcon />}
            disabled={loading}
            sx={{ px: 3, py: 1 }}
          >
            Select File
          </Button>
        </label>
        
        {selectedFile && (
          <Button
            variant="contained"
            size="large"
            startIcon={<UploadIcon />}
            onClick={handleUpload}
            disabled={loading}
            sx={{ px: 4, py: 1 }}
          >
            {loading ? 'Uploading...' : 'Upload & Analyze'}
          </Button>
        )}
      </Box>
      
      <Typography variant="caption" display="block" sx={{ mt: 2, color: 'text.secondary' }}>
        Supported: PDF files up to 10MB • Powered by Amazon Nova Pro
      </Typography>
    </Paper>
  );
};

export default DocumentUploader;
