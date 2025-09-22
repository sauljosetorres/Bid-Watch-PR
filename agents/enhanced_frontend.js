/**
 * Enhanced Frontend Integration for AI Agents
 * Replaces the existing generateRFPResponse function
 */

// Enhanced generate function with agent integration
function generateRFPResponseWithAgent() {
    if (!selectedOpportunity || !selectedTemplate) {
        alert('Please select an opportunity and template first.');
        return;
    }
    
    // Show progress
    document.getElementById('generate-btn').style.display = 'none';
    document.getElementById('generation-progress').style.display = 'block';
    
    // Enhanced request data with PDF source
    const requestData = {
        bid_number: selectedOpportunity.bid_number,
        response_type: selectedTemplate,
        source_url: selectedOpportunity.source_url || selectedOpportunity.url, // PDF source URL
        contact_person: document.getElementById('contact-person').value,
        contact_email: document.getElementById('contact-email').value,
        contact_phone: document.getElementById('contact-phone').value,
        generate_docx: document.getElementById('generate-docx').checked,
        // Additional context for agents
        opportunity_data: {
            title: selectedOpportunity.title,
            description: selectedOpportunity.description,
            deadline: selectedOpportunity.deadline,
            agency: selectedOpportunity.agency
        }
    };
    
    console.log('🤖 Invoking AI Agent for:', selectedTemplate);
    console.log('📄 PDF Source:', requestData.source_url);
    
    // Call enhanced API with agent routing
    fetch('/api/generate-rfp-response-with-agent', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(requestData)
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        return response.json();
    })
    .then(data => {
        console.log('✅ Agent Response:', data);
        displayAgentResponse(data);
    })
    .catch(error => {
        console.error('❌ Agent Error:', error);
        displayError(error.message);
    })
    .finally(() => {
        // Hide progress
        document.getElementById('generation-progress').style.display = 'none';
        document.getElementById('generate-btn').style.display = 'block';
    });
}

function displayAgentResponse(data) {
    const responseSection = document.getElementById('response-section');
    const responseContent = document.getElementById('response-content');
    
    // Enhanced response display with agent info
    responseContent.innerHTML = `
        <div class="agent-info alert alert-info">
            <h5><i class="fas fa-robot"></i> AI Agent Response</h5>
            <div class="row">
                <div class="col-md-3">
                    <strong>Agent Type:</strong> ${data.agent_type}
                </div>
                <div class="col-md-3">
                    <strong>PDF Pages:</strong> ${data.pdf_analysis?.pages_processed || 'N/A'}
                </div>
                <div class="col-md-3">
                    <strong>Content Length:</strong> ${data.pdf_analysis?.content_length || 'N/A'} chars
                </div>
                <div class="col-md-3">
                    <strong>Processing Time:</strong> <span id="processing-time">Calculating...</span>
                </div>
            </div>
        </div>
        
        <div class="response-sections">
            <h4>Generated Sections:</h4>
            <div class="sections-list">
                ${data.response.sections.map(section => 
                    `<span class="badge badge-primary">${section}</span>`
                ).join(' ')}
            </div>
        </div>
        
        <div class="response-text">
            <h4>Response Content:</h4>
            <div class="content-box">
                ${formatResponseContent(data.response.content)}
            </div>
        </div>
        
        <div class="response-actions">
            <button class="btn btn-success" onclick="downloadAgentResponse('${data.response_id}')">
                <i class="fas fa-download"></i> Download Response
            </button>
            <button class="btn btn-info" onclick="editAgentResponse('${data.response_id}')">
                <i class="fas fa-edit"></i> Edit Response
            </button>
            <button class="btn btn-warning" onclick="regenerateWithAgent()">
                <i class="fas fa-redo"></i> Regenerate
            </button>
        </div>
    `;
    
    // Update metadata
    document.getElementById('generation-time').textContent = new Date(data.generated_at).toLocaleString();
    document.getElementById('word-count').textContent = data.response.word_count;
    document.getElementById('response-type-display').textContent = data.response_type;
    document.getElementById('response-id').textContent = data.response_id;
    
    // Show response section
    responseSection.style.display = 'block';
    responseSection.scrollIntoView({ behavior: 'smooth' });
    
    // Calculate processing time
    calculateProcessingTime(data.generated_at);
}

function formatResponseContent(content) {
    // Enhanced formatting for better readability
    return content
        .replace(/\n\n/g, '</p><p>')
        .replace(/\n/g, '<br>')
        .replace(/^/, '<p>')
        .replace(/$/, '</p>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>');
}

function calculateProcessingTime(generatedAt) {
    const startTime = new Date(generatedAt);
    const endTime = new Date();
    const processingTime = Math.round((endTime - startTime) / 1000);
    
    document.getElementById('processing-time').textContent = `${processingTime}s`;
}

function displayError(errorMessage) {
    const responseSection = document.getElementById('response-section');
    const responseContent = document.getElementById('response-content');
    
    responseContent.innerHTML = `
        <div class="alert alert-danger">
            <h5><i class="fas fa-exclamation-triangle"></i> Agent Processing Error</h5>
            <p>${errorMessage}</p>
            <button class="btn btn-warning" onclick="regenerateWithAgent()">
                <i class="fas fa-redo"></i> Try Again
            </button>
        </div>
    `;
    
    responseSection.style.display = 'block';
}

function regenerateWithAgent() {
    if (confirm('Regenerate response with AI Agent? This will create a new response.')) {
        generateRFPResponseWithAgent();
    }
}

function downloadAgentResponse(responseId) {
    // Enhanced download with agent metadata
    window.open(`/api/download-agent-response/${responseId}`, '_blank');
}

function editAgentResponse(responseId) {
    // Open response editor
    alert(`Edit functionality for response ${responseId} - Coming soon!`);
}

// Replace the existing function
window.generateRFPResponse = generateRFPResponseWithAgent;

console.log('🤖 AI Agents Frontend Integration Loaded');
