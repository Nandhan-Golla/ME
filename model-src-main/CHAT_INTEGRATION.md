# Enhanced Chat Integration for Q-VEDHA

## Overview
The Q-VEDHA platform now includes dynamic chat functionality for both clinical research and general research queries, with context-aware responses based on current analysis runs.

## Chat Types

### 1. Research Chat (`/api/chat`)
- **Purpose**: General research queries and analysis discussion
- **Context**: Uses current run data, analysis results, and research context
- **Features**: 
  - Run-specific context awareness
  - Analysis result referencing
  - Quantum computation explanations
  - Molecule design rationale

### 2. Clinical Chat (`/api/chat/clinical`)
- **Purpose**: Clinical research-focused queries with patient context
- **Context**: Patient data, clinical implications, safety considerations
- **Features**:
  - Patient-specific analysis
  - Safety-first approach
  - Research disclaimers
  - Clinical validation requirements

## API Endpoints

### Enhanced Chat Endpoint
```javascript
POST /api/chat
{
  "message": "Your question here",
  "runId": "optional-run-id",
  "context": {
    "additional": "context"
  },
  "chatType": "research" // or "clinical"
}
```

**Response:**
```javascript
{
  "success": true,
  "response": {
    "text": "AI response",
    "timestamp": "2025-01-01T00:00:00.000Z",
    "runId": "run-id",
    "context": "research_chat",
    "contextUsed": true
  },
  "chatType": "research",
  "runId": "run-id"
}
```

### Clinical Chat Endpoint
```javascript
POST /api/chat/clinical
{
  "message": "Clinical research question",
  "runId": "run-id",
  "patientData": {
    "demographics": {...},
    "conditions": [...],
    "labs": [...]
  },
  "context": {...}
}
```

### Chat History
```javascript
GET /api/chat/:runId/history
```

**Response:**
```javascript
{
  "success": true,
  "chatHistory": [
    {
      "timestamp": "2025-01-01T00:00:00.000Z",
      "type": "research",
      "message": "User question",
      "response": "AI response",
      "context": {...}
    }
  ],
  "runId": "run-id"
}
```

## Context Awareness

### Run Data Context
The chat system automatically includes:
- Current run status
- Number of uploaded files
- Patient data availability
- Analysis progress (synopsis, targets, molecules)
- Quantum computation results
- Best candidate molecules (λ ≥ 0.8)

### Dynamic Responses
Based on run context, the AI can:
- Reference specific molecules by SMILES notation
- Explain VQE energy traces
- Discuss QAOA feature selection results
- Analyze patient-specific implications
- Suggest next research steps

## Example Interactions

### Research Chat Examples
```
User: "Why did the VQE algorithm converge to -1.2 Ha for molecule CC(C)CC1=CC=C(C=C1)C(C)C(=O)O?"

AI: "The VQE convergence to -1.2 Ha for your ibuprofen-like molecule (SMILES: CC(C)CC1=CC=C(C=C1)C(C)C(=O)O) indicates a stable ground state configuration. This energy value suggests favorable molecular orbital interactions, particularly in the aromatic ring system and the carboxylic acid group. The convergence trace shows 47 iterations, indicating good optimization stability..."
```

### Clinical Chat Examples
```
User: "What are the safety implications of this molecule for a 45-year-old diabetic patient?"

AI: "**RESEARCH ANALYSIS - NOT CLINICAL ADVICE**

For your 45-year-old diabetic patient context, the proposed molecule shows several research considerations:

**Safety Profile Analysis:**
1. **Metabolic Interactions**: Given the patient's diabetes (HbA1c: 7.2%), monitor for glucose metabolism effects
2. **Renal Considerations**: Molecular weight (206.28 Da) suggests renal clearance pathway
3. **Drug Interactions**: Potential interactions with Metformin based on structural analysis

**Research Recommendations:**
- In vitro hepatotoxicity screening required
- Glucose tolerance studies needed
- Clinical validation mandatory

**Limitations**: This analysis is based on computational predictions and requires extensive clinical validation..."
```

## Integration with Frontend

### Chat Component Features
- **Context Switching**: Toggle between research and clinical modes
- **Run Association**: Automatically link chats to current analysis runs
- **History Persistence**: Store and retrieve chat history per run
- **Real-time Updates**: Dynamic context as analysis progresses

### Implementation Example
```javascript
// Research chat
const response = await fetch('/api/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    message: userMessage,
    runId: currentRunId,
    chatType: 'research',
    context: {
      currentStage: analysisStage,
      molecules: candidateMolecules
    }
  })
});

// Clinical chat
const clinicalResponse = await fetch('/api/chat/clinical', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    message: userMessage,
    runId: currentRunId,
    patientData: extractedPatientData,
    context: { clinicalFocus: true }
  })
});
```

## Safety and Compliance

### Research Disclaimers
All chat responses include:
- "FOR RESEARCH PURPOSES ONLY"
- "NOT FOR CLINICAL DECISION MAKING"
- "REQUIRES CLINICAL VALIDATION"
- "CONSULT HEALTHCARE PROFESSIONALS"

### Data Privacy
- Chat history stored locally with run data
- No external data transmission beyond configured APIs
- Patient data anonymization in logs
- Secure context handling

## Configuration

### Environment Variables
```bash
GEM="your_gemini_api_key"  # Required for full chat functionality
PORT=5000                  # Backend port (default)
```

### Fallback Mode
When Gemini API is unavailable:
- Provides basic context information
- Shows run status and progress
- Offers general guidance
- Maintains safety disclaimers

## Best Practices

### For Researchers
1. **Be Specific**: Reference specific molecules, runs, or analysis stages
2. **Ask Follow-ups**: Build on previous responses for deeper insights
3. **Verify Results**: Always validate AI suggestions with literature
4. **Document Decisions**: Use chat history for research audit trails

### For Clinical Research
1. **Patient Context**: Always provide relevant patient data
2. **Safety First**: Focus on safety implications and contraindications
3. **Validation Required**: Emphasize need for clinical validation
4. **Ethical Considerations**: Maintain research ethics standards

## Troubleshooting

### Common Issues
- **No Context**: Ensure runId is provided for context-aware responses
- **API Errors**: Check Gemini API key configuration
- **Missing History**: Verify database connectivity
- **Slow Responses**: Large context may increase response time

### Performance Tips
- Limit context size for faster responses
- Use specific questions for better answers
- Clear chat history periodically
- Monitor API usage limits