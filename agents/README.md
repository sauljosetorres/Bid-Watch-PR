# AI Agents for RFP Processing

This feature branch implements 5 specialized AI agents that automatically download PDFs from opportunity sources, analyze the content, and generate tailored RFP responses.

## Architecture

```
User Selection → Agent Router → Specialized Agent → PDF Download → Analysis → Response Generation
```

## Agents

### 1. Complete RFP Agent (`complete-rfp-agent`)
- **Purpose**: Comprehensive RFP responses with all sections
- **Sections**: Executive Summary, Technical Approach, AWS Services, Timeline, Compliance, Cost Benefits, Qualifications
- **Estimated Time**: 2-3 minutes

### 2. Executive Summary Agent (`executive-summary-agent`)
- **Purpose**: High-level overview for decision makers
- **Sections**: Executive Summary
- **Estimated Time**: 30-60 seconds

### 3. Technical Approach Agent (`technical-approach-agent`)
- **Purpose**: Detailed technical solutions and architecture
- **Sections**: Solution Architecture, Implementation, Security, Integration
- **Estimated Time**: 1-2 minutes

### 4. Clarification Questions Agent (`clarification-questions-agent`)
- **Purpose**: Strategic questions to understand requirements better
- **Sections**: Technical Requirements, Project Scope, Integrations, Compliance
- **Estimated Time**: 1-2 minutes

### 5. Pricing Agent (`pricing-agent`)
- **Purpose**: Cost analysis and financial benefits
- **Sections**: Cost Structure, ROI Analysis, Cost Optimization
- **Estimated Time**: 1 minute

## Workflow

1. **User selects opportunity** from the existing list
2. **User chooses response type** (maps to specific agent)
3. **User clicks "Generate RFP Response"**
4. **Agent Router** dispatches to appropriate specialized agent
5. **Specialized Agent**:
   - Downloads PDF from source URL
   - Extracts and analyzes content
   - Generates tailored response using Claude
   - Saves response to S3
6. **Frontend displays** enhanced response with agent metadata

## Deployment

```bash
cd agents
python deploy_agents.py
```

This creates 6 Lambda functions:
- `agent-router-agent` (main router)
- `complete-rfp-agent`
- `executive-summary-agent`
- `technical-approach-agent`
- `clarification-questions-agent`
- `pricing-agent`

## Integration

### API Gateway
Update your API Gateway to route `/api/generate-rfp-response-with-agent` to `agent-router-agent`

### Frontend
Include `enhanced_frontend.js` to replace the existing `generateRFPResponse` function

## Features

- **PDF Auto-Download**: Agents automatically fetch PDFs from source URLs
- **Specialized Analysis**: Each agent focuses on its domain expertise
- **Enhanced Responses**: Tailored content based on response type
- **Metadata Tracking**: Processing time, PDF analysis, agent type
- **S3 Storage**: All responses saved with organized structure

## Development Notes

- Uses Claude 3 Haiku via Bedrock for AI generation
- PDF processing with PyPDF2 (can be enhanced with Textract)
- Modular agent architecture for easy extension
- Error handling and logging throughout
- Compatible with existing RFP generator interface

## Next Steps

1. Deploy agents to AWS Lambda
2. Update API Gateway routing
3. Test with real opportunities
4. Enhance PDF processing for complex documents
5. Add browser automation for protected PDFs
