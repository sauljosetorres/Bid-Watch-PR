import React, { useState } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  Tabs,
  Tab,
  Button,
  IconButton,
  Tooltip,
  Paper
} from '@mui/material';
import {
  ContentCopy as CopyIcon,
  Download as DownloadIcon,
  Edit as EditIcon
} from '@mui/icons-material';

const ResponseViewer = ({ responses }) => {
  const [activeTab, setActiveTab] = useState(0);
  const [editMode, setEditMode] = useState({});

  const sectionTitles = {
    technical_approach: 'Technical Approach',
    past_performance: 'Past Performance',
    management_approach: 'Management Approach',
    executive_summary: 'Executive Summary'
  };

  const responseKeys = Object.keys(responses);

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
  };

  const handleCopy = (content) => {
    navigator.clipboard.writeText(content);
    // You could add a snackbar notification here
  };

  const handleDownload = () => {
    const content = responseKeys.map(key => 
      `# ${sectionTitles[key]}\n\n${responses[key]}\n\n`
    ).join('---\n\n');
    
    const blob = new Blob([content], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'rfp-response.md';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  if (responseKeys.length === 0) {
    return null;
  }

  return (
    <Card>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Typography variant="h6">
            Generated Responses
          </Typography>
          
          <Box>
            <Tooltip title="Download All Sections">
              <IconButton onClick={handleDownload}>
                <DownloadIcon />
              </IconButton>
            </Tooltip>
          </Box>
        </Box>

        <Tabs 
          value={activeTab} 
          onChange={handleTabChange}
          variant="scrollable"
          scrollButtons="auto"
          sx={{ borderBottom: 1, borderColor: 'divider', mb: 2 }}
        >
          {responseKeys.map((key, index) => (
            <Tab 
              key={key}
              label={sectionTitles[key]} 
              id={`response-tab-${index}`}
            />
          ))}
        </Tabs>

        {responseKeys.map((key, index) => (
          <Box
            key={key}
            role="tabpanel"
            hidden={activeTab !== index}
            id={`response-tabpanel-${index}`}
          >
            {activeTab === index && (
              <Paper 
                variant="outlined" 
                sx={{ p: 3, bgcolor: 'grey.50', position: 'relative' }}
              >
                {/* Action Buttons */}
                <Box 
                  sx={{ 
                    position: 'absolute', 
                    top: 8, 
                    right: 8,
                    display: 'flex',
                    gap: 1
                  }}
                >
                  <Tooltip title="Copy to Clipboard">
                    <IconButton 
                      size="small"
                      onClick={() => handleCopy(responses[key])}
                    >
                      <CopyIcon fontSize="small" />
                    </IconButton>
                  </Tooltip>
                  
                  <Tooltip title="Edit Response">
                    <IconButton 
                      size="small"
                      onClick={() => setEditMode({...editMode, [key]: !editMode[key]})}
                    >
                      <EditIcon fontSize="small" />
                    </IconButton>
                  </Tooltip>
                </Box>

                <Typography variant="h6" gutterBottom sx={{ pr: 8 }}>
                  {sectionTitles[key]}
                </Typography>
                
                {editMode[key] ? (
                  <Box>
                    <textarea
                      style={{
                        width: '100%',
                        minHeight: '300px',
                        padding: '12px',
                        border: '1px solid #ccc',
                        borderRadius: '4px',
                        fontFamily: 'inherit',
                        fontSize: '14px',
                        lineHeight: '1.5'
                      }}
                      defaultValue={responses[key]}
                    />
                    <Box sx={{ mt: 2, display: 'flex', gap: 1 }}>
                      <Button 
                        variant="contained" 
                        size="small"
                        onClick={() => setEditMode({...editMode, [key]: false})}
                      >
                        Save Changes
                      </Button>
                      <Button 
                        variant="outlined" 
                        size="small"
                        onClick={() => setEditMode({...editMode, [key]: false})}
                      >
                        Cancel
                      </Button>
                    </Box>
                  </Box>
                ) : (
                  <Typography 
                    variant="body1" 
                    component="div"
                    sx={{ 
                      whiteSpace: 'pre-wrap',
                      lineHeight: 1.6,
                      '& p': { mb: 2 }
                    }}
                  >
                    {responses[key]}
                  </Typography>
                )}
              </Paper>
            )}
          </Box>
        ))}
      </CardContent>
    </Card>
  );
};

export default ResponseViewer;
