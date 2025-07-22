# API Documentation

## Overview
The RFP/RFI GenAI Platform provides RESTful APIs for document processing, response generation, and workflow management.

## Base URL
```
https://api.rfp-platform.com/v1
```

## Authentication
All API requests require authentication using AWS IAM or API keys.

```bash
# Using AWS CLI credentials
aws configure

# Using API Key (Header)
Authorization: Bearer YOUR_API_KEY
```

## Endpoints

### Document Management

#### Upload RFP/RFI Document
```http
POST /documents/upload
Content-Type: multipart/form-data

Parameters:
- file: Document file (PDF, DOC, DOCX)
- metadata: JSON object with document metadata
```

**Response:**
```json
{
  "documentId": "uuid-string",
  "status": "uploaded",
  "s3Location": "s3://bucket/key",
  "createdAt": "2025-01-22T17:00:00Z"
}
```

#### Get Document Analysis
```http
GET /documents/{documentId}/analysis
```

**Response:**
```json
{
  "documentId": "uuid-string",
  "analysis": {
    "requirements": ["req1", "req2"],
    "deadline": "2025-02-15",
    "evaluationCriteria": ["criteria1", "criteria2"],
    "technicalSpecs": "detailed specs"
  },
  "status": "analyzed"
}
```

### Response Generation

#### Generate Response Section
```http
POST /responses/generate
Content-Type: application/json

{
  "documentId": "uuid-string",
  "sectionType": "technical_approach",
  "customPrompt": "optional custom instructions"
}
```

**Response:**
```json
{
  "responseId": "uuid-string",
  "sectionType": "technical_approach",
  "generatedContent": "AI-generated response content",
  "status": "generated",
  "createdAt": "2025-01-22T17:00:00Z"
}
```

### Workflow Management

#### Start Processing Workflow
```http
POST /workflows/start
Content-Type: application/json

{
  "documentId": "uuid-string",
  "workflowType": "full_analysis",
  "options": {
    "generateAllSections": true,
    "includeCompliance": true
  }
}
```

**Response:**
```json
{
  "workflowId": "uuid-string",
  "status": "started",
  "estimatedCompletion": "2025-01-22T17:10:00Z"
}
```

## Error Handling

All errors follow this format:
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable error message",
    "details": "Additional error details"
  }
}
```

### Common Error Codes
- `DOCUMENT_NOT_FOUND`: Document ID not found
- `INVALID_FILE_FORMAT`: Unsupported file format
- `PROCESSING_FAILED`: Document processing failed
- `RATE_LIMIT_EXCEEDED`: Too many requests
- `UNAUTHORIZED`: Invalid authentication
