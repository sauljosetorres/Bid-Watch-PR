import React, { useState } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Button,
  Grid,
  TextField,
  Box,
  Chip,
  Divider
} from '@mui/material';
import {
  AutoAwesome as AIIcon,
  Business as BusinessIcon,
  Timeline as TimelineIcon,
  Assignment as AssignmentIcon,
  Star as StarIcon
} from '@mui/icons-material';

const ResponseGenerator = ({ onGenerate, loading, responses }) => {
  const [customPrompt, setCustomPrompt] = useState('');
  const [selectedSection, setSelectedSection] = useState(null);

  const sectionTypes = [
    {
      id: 'technical_approach',
      title: 'Technical Approach',
      description: 'Detailed methodology and technical solutions',
      icon: <TimelineIcon />,
      color: 'primary'
    },
    {
      id: 'past_performance',
      title: 'Past Performance',
      description: 'Relevant experience and successful projects',
      icon: <StarIcon />,
      color: 'success'
    },
    {
      id: 'management_approach',
      title: 'Management Approach',
      description: 'Project management and team structure',
      icon: <BusinessIcon />,
      color: 'info'
    },
    {
      id: 'executive_summary',
      title: 'Executive Summary',
      description: 'High-level overview and value proposition',
      icon: <AssignmentIcon />,
      color: 'warning'
    }
  ];

  const handleGenerate = (sectionType) => {
    setSelectedSection(sectionType);
    onGenerate(sectionType, customPrompt);
  };

  const isGenerated = (sectionId) => {
    return responses && responses[sectionId];
  };

  const isGenerating = (sectionId) => {
    return loading && selectedSection === sectionId;
  };

  return (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          Generate Response Sections
        </Typography>
        
        <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
          Use Claude 4 to generate professional proposal sections based on the analyzed requirements
        </Typography>

        {/* Custom Prompt */}
        <TextField
          fullWidth
          multiline
          rows={3}
          label="Custom Instructions (Optional)"
          placeholder="Add specific instructions or context for the AI to consider..."
          value={customPrompt}
          onChange={(e) => setCustomPrompt(e.target.value)}
          sx={{ mb: 3 }}
        />

        <Divider sx={{ mb: 3 }} />

        {/* Section Generation Buttons */}
        <Grid container spacing={2}>
          {sectionTypes.map((section) => (
            <Grid item xs={12} sm={6} key={section.id}>
              <Card 
                variant="outlined" 
                sx={{ 
                  height: '100%',
                  cursor: 'pointer',
                  '&:hover': { boxShadow: 2 },
                  border: isGenerated(section.id) ? '2px solid' : '1px solid',
                  borderColor: isGenerated(section.id) ? 'success.main' : 'divider'
                }}
              >
                <CardContent>
                  <Box display="flex" alignItems="center" gap={1} mb={1}>
                    {section.icon}
                    <Typography variant="subtitle1" fontWeight="bold">
                      {section.title}
                    </Typography>
                    {isGenerated(section.id) && (
                      <Chip 
                        label="Generated" 
                        size="small" 
                        color="success" 
                        variant="outlined"
                      />
                    )}
                  </Box>
                  
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                    {section.description}
                  </Typography>
                  
                  <Button
                    fullWidth
                    variant={isGenerated(section.id) ? "outlined" : "contained"}
                    color={section.color}
                    startIcon={<AIIcon />}
                    onClick={() => handleGenerate(section.id)}
                    disabled={isGenerating(section.id)}
                  >
                    {isGenerating(section.id) 
                      ? 'Generating...' 
                      : isGenerated(section.id) 
                        ? 'Regenerate' 
                        : 'Generate'
                    }
                  </Button>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>

        {/* Generation Status */}
        {loading && (
          <Box sx={{ mt: 3, p: 2, bgcolor: 'primary.50', borderRadius: 1 }}>
            <Typography variant="body2" color="primary">
              <AIIcon sx={{ fontSize: 16, mr: 1, verticalAlign: 'middle' }} />
              Claude 4 is generating your {selectedSection?.replace('_', ' ')} section...
            </Typography>
          </Box>
        )}
      </CardContent>
    </Card>
  );
};

export default ResponseGenerator;
