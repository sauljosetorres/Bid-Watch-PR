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
  Paper,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Chip,
  Divider
} from '@mui/material';
import {
  ContentCopy as CopyIcon,
  Download as DownloadIcon,
  Edit as EditIcon,
  ExpandMore as ExpandMoreIcon,
  Cloud as AWSIcon,
  Architecture as ArchIcon,
  Security as SecurityIcon,
  Speed as SpeedIcon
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

  const sectionIcons = {
    technical_approach: <ArchIcon />,
    past_performance: <SpeedIcon />,
    management_approach: <SecurityIcon />,
    executive_summary: <AWSIcon />
  };

  const responseKeys = Object.keys(responses);

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
  };

  const handleCopy = (content) => {
    navigator.clipboard.writeText(content);
  };

  const handleDownload = () => {
    const content = responseKeys.map(key => 
      `# ${sectionTitles[key]}\\n\\n${responses[key]}\\n\\n`
    ).join('---\\n\\n');
    
    const blob = new Blob([content], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'aws-rfp-response.md';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const parseStructuredContent = (content) => {
    // Parse content into structured sections
    const lines = content.split('\\n');
    const sections = [];
    let currentSection = null;
    let currentContent = [];

    lines.forEach(line => {
      const trimmedLine = line.trim();
      
      // Check if it's a heading (starts with number or has specific patterns)
      if (trimmedLine.match(/^\\d+\\.|^[A-Z][^a-z]*:$|^#{1,3}\\s/)) {
        // Save previous section
        if (currentSection) {
          sections.push({
            title: currentSection,
            content: currentContent.join('\\n').trim()
          });
        }
        
        // Start new section
        currentSection = trimmedLine.replace(/^\\d+\\.\\s*|^#{1,3}\\s*|:$/g, '');
        currentContent = [];
      } else if (trimmedLine) {
        currentContent.push(line);
      }
    });

    // Add the last section
    if (currentSection) {
      sections.push({
        title: currentSection,
        content: currentContent.join('\\n').trim()
      });
    }

    return sections.length > 0 ? sections : [{ title: 'Response', content }];
  };

  const highlightAWSServices = (text) => {
    const awsServices = [
      'Amazon S3', 'Amazon EC2', 'AWS Lambda', 'Amazon RDS', 'Amazon DynamoDB',
      'Amazon CloudFront', 'Amazon VPC', 'AWS IAM', 'Amazon EKS', 'Amazon ECS',
      'Amazon SageMaker', 'Amazon Bedrock', 'Amazon Kendra', 'Amazon Comprehend',
      'AWS Step Functions', 'Amazon API Gateway', 'AWS CloudFormation',
      'Amazon CloudWatch', 'AWS Config', 'Amazon GuardDuty', 'AWS Security Hub',
      'Amazon Athena', 'Amazon Redshift', 'AWS Glue', 'Amazon EMR',
      'AWS Well-Architected Framework', 'AWS Professional Services'
    ];

    let highlightedText = text;
    awsServices.forEach(service => {
      const regex = new RegExp(`\\\\b${service}\\\\b`, 'gi');
      highlightedText = highlightedText.replace(regex, 
        `<span style="background-color: #ff9900; color: white; padding: 2px 4px; border-radius: 3px; font-weight: bold;">${service}</span>`
      );
    });

    return highlightedText;
  };

  if (responseKeys.length === 0) {
    return null;
  }

  return (
    <Card>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Box display="flex" alignItems="center" gap={1}>
            <AWSIcon sx={{ color: '#ff9900' }} />
            <Typography variant="h6">
              AWS Solutions Architect Response
            </Typography>
            <Chip 
              label="AI-Generated" 
              size="small" 
              color="primary" 
              variant="outlined"
            />
          </Box>
          
          <Box>
            <Tooltip title="Download AWS Response">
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
              icon={sectionIcons[key]}
              label={sectionTitles[key]} 
              id={`response-tab-${index}`}
              sx={{ 
                '& .MuiTab-iconWrapper': { 
                  color: '#ff9900' 
                }
              }}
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
                sx={{ p: 0, bgcolor: 'grey.50', position: 'relative' }}
              >
                {/* Action Buttons */}
                <Box 
                  sx={{ 
                    position: 'absolute', 
                    top: 8, 
                    right: 8,
                    display: 'flex',
                    gap: 1,
                    zIndex: 1
                  }}
                >
                  <Tooltip title="Copy to Clipboard">
                    <IconButton 
                      size="small"
                      onClick={() => handleCopy(responses[key])}
                      sx={{ bgcolor: 'white', boxShadow: 1 }}
                    >
                      <CopyIcon fontSize="small" />
                    </IconButton>
                  </Tooltip>
                  
                  <Tooltip title="Edit Response">
                    <IconButton 
                      size="small"
                      onClick={() => setEditMode({...editMode, [key]: !editMode[key]})}
                      sx={{ bgcolor: 'white', boxShadow: 1 }}
                    >
                      <EditIcon fontSize="small" />
                    </IconButton>
                  </Tooltip>
                </Box>

                <Box sx={{ p: 3, pr: 8 }}>
                  <Box display="flex" alignItems="center" gap={1} mb={2}>
                    {sectionIcons[key]}
                    <Typography variant="h6" sx={{ color: '#ff9900' }}>
                      {sectionTitles[key]}
                    </Typography>
                    <Chip 
                      label="AWS Senior Solutions Architect" 
                      size="small" 
                      sx={{ 
                        bgcolor: '#ff9900', 
                        color: 'white',
                        fontWeight: 'bold'
                      }}
                    />
                  </Box>
                  
                  {editMode[key] ? (
                    <Box>
                      <textarea
                        style={{
                          width: '100%',
                          minHeight: '400px',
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
                          sx={{ bgcolor: '#ff9900', '&:hover': { bgcolor: '#e68900' } }}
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
                    <Box>
                      {parseStructuredContent(responses[key]).map((section, sectionIndex) => (
                        <Accordion 
                          key={sectionIndex}
                          defaultExpanded={sectionIndex === 0}
                          sx={{ 
                            mb: 1,
                            '&:before': { display: 'none' },
                            boxShadow: 1
                          }}
                        >
                          <AccordionSummary
                            expandIcon={<ExpandMoreIcon />}
                            sx={{ 
                              bgcolor: '#f5f5f5',
                              '& .MuiAccordionSummary-content': {
                                alignItems: 'center'
                              }
                            }}
                          >
                            <Typography 
                              variant="subtitle1" 
                              fontWeight="bold"
                              sx={{ color: '#232f3e' }}
                            >
                              {section.title}
                            </Typography>
                          </AccordionSummary>
                          <AccordionDetails sx={{ bgcolor: 'white' }}>
                            <Typography 
                              variant="body1" 
                              component="div"
                              sx={{ 
                                whiteSpace: 'pre-wrap',
                                lineHeight: 1.6,
                                '& p': { mb: 2 }
                              }}
                              dangerouslySetInnerHTML={{
                                __html: highlightAWSServices(section.content)
                              }}
                            />
                          </AccordionDetails>
                        </Accordion>
                      ))}
                    </Box>
                  )}
                </Box>
              </Paper>
            )}
          </Box>
        ))}

        <Divider sx={{ my: 2 }} />
        
        <Box sx={{ textAlign: 'center', py: 2 }}>
          <Typography variant="caption" color="text.secondary">
            Generated by Claude 3 Haiku • AWS Solutions Architecture Best Practices
          </Typography>
        </Box>
      </CardContent>
    </Card>
  );
};

export default ResponseViewer;
