import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Button,
  Alert,
  Box,
  Typography,
  Chip
} from '@mui/material';
import {
  Settings as SettingsIcon,
  CheckCircle as CheckIcon,
  Warning as WarningIcon
} from '@mui/icons-material';

const AWSConfig = ({ open, onClose, onConfigured }) => {
  const [config, setConfig] = useState({
    accessKeyId: '',
    secretAccessKey: '',
    region: 'us-east-1'
  });
  const [isConfigured, setIsConfigured] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    // Check if AWS is already configured
    checkAWSConfig();
  }, []);

  const checkAWSConfig = () => {
    try {
      const AWS = window.AWS;
      if (AWS && AWS.config.credentials) {
        setIsConfigured(true);
      }
    } catch (err) {
      console.log('AWS not configured yet');
    }
  };

  const handleConfigSubmit = () => {
    try {
      const AWS = window.AWS;
      
      // Configure AWS SDK
      AWS.config.update({
        accessKeyId: config.accessKeyId,
        secretAccessKey: config.secretAccessKey,
        region: config.region
      });

      // Test the configuration
      const sts = new AWS.STS();
      sts.getCallerIdentity({}, (err, data) => {
        if (err) {
          setError('Invalid AWS credentials. Please check your access key and secret.');
        } else {
          setIsConfigured(true);
          setError(null);
          onConfigured();
          onClose();
        }
      });

    } catch (err) {
      setError('Error configuring AWS SDK: ' + err.message);
    }
  };

  const handleInputChange = (field) => (event) => {
    setConfig(prev => ({
      ...prev,
      [field]: event.target.value
    }));
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>
        <Box display="flex" alignItems="center" gap={1}>
          <SettingsIcon />
          AWS Configuration
          {isConfigured && <Chip icon={<CheckIcon />} label="Configured" color="success" size="small" />}
        </Box>
      </DialogTitle>
      
      <DialogContent>
        <Alert severity="info" sx={{ mb: 3 }}>
          <Typography variant="body2">
            <strong>For Demo Purposes:</strong> Enter your AWS credentials to enable direct S3 upload and Lambda invocation.
            In production, use IAM roles or temporary credentials.
          </Typography>
        </Alert>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
          <TextField
            label="AWS Access Key ID"
            value={config.accessKeyId}
            onChange={handleInputChange('accessKeyId')}
            fullWidth
            type="password"
            placeholder="AKIA..."
          />
          
          <TextField
            label="AWS Secret Access Key"
            value={config.secretAccessKey}
            onChange={handleInputChange('secretAccessKey')}
            fullWidth
            type="password"
            placeholder="Enter your secret access key"
          />
          
          <TextField
            label="AWS Region"
            value={config.region}
            onChange={handleInputChange('region')}
            fullWidth
            placeholder="us-east-1"
          />
        </Box>

        <Alert severity="warning" sx={{ mt: 2 }}>
          <Typography variant="body2">
            <WarningIcon sx={{ fontSize: 16, mr: 1, verticalAlign: 'middle' }} />
            <strong>Security Note:</strong> Never use root credentials. Create an IAM user with minimal required permissions:
            <br />• S3: PutObject, GetObject on your RFP buckets
            <br />• Lambda: InvokeFunction on your RFP functions
            <br />• DynamoDB: GetItem, PutItem on RFP-Metadata table
          </Typography>
        </Alert>
      </DialogContent>
      
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button 
          onClick={handleConfigSubmit} 
          variant="contained"
          disabled={!config.accessKeyId || !config.secretAccessKey}
        >
          Configure AWS
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default AWSConfig;
