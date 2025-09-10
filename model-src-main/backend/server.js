const express = require('express');
const cors = require('cors');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const { v4: uuidv4 } = require('uuid');
require('dotenv').config({ path: '../.env' });

const geminiService = require('./services/geminiService');
const quantumService = require('./services/quantumService');
const alphafoldService = require('./services/alphafoldService');
const databaseService = require('./services/databaseService');
const fileProcessor = require('./services/fileProcessor');

const app = express();
const PORT = process.env.PORT || 5000;

// Middleware
app.use(cors());
app.use(express.json({ limit: '50mb' }));
app.use(express.urlencoded({ extended: true, limit: '50mb' }));

// File upload configuration
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    const uploadDir = './uploads';
    if (!fs.existsSync(uploadDir)) {
      fs.mkdirSync(uploadDir, { recursive: true });
    }
    cb(null, uploadDir);
  },
  filename: (req, file, cb) => {
    cb(null, `${uuidv4()}-${file.originalname}`);
  }
});

const upload = multer({ 
  storage,
  limits: { fileSize: 50 * 1024 * 1024 }, // 50MB limit
  fileFilter: (req, file, cb) => {
    const allowedTypes = /pdf|doc|docx|txt|csv|json|jpg|jpeg|png/;
    const extname = allowedTypes.test(path.extname(file.originalname).toLowerCase());
    const mimetype = allowedTypes.test(file.mimetype);
    
    if (mimetype && extname) {
      return cb(null, true);
    } else {
      cb(new Error('Invalid file type'));
    }
  }
});

// Initialize database
databaseService.initialize();

// Routes

// Health check
app.get('/api/health', (req, res) => {
  res.json({ 
    status: 'healthy', 
    timestamp: new Date().toISOString(),
    services: {
      gemini: !!process.env.GEM,
      ionq: !!process.env.IONQ,
      database: true
    }
  });
});

// File upload and run creation
app.post('/api/upload', upload.array('files', 10), async (req, res) => {
  try {
    const runId = uuidv4();
    const files = req.files || [];
    
    // Create new run record
    const run = await databaseService.createRun({
      id: runId,
      status: 'processing',
      files: files.map(f => ({
        filename: f.filename,
        originalname: f.originalname,
        size: f.size,
        mimetype: f.mimetype
      })),
      created_at: new Date().toISOString()
    });

    // Process files asynchronously
    processFilesAsync(runId, files);

    res.json({
      success: true,
      runId,
      filesUploaded: files.length,
      message: 'Files uploaded successfully. Processing started.'
    });
  } catch (error) {
    console.error('Upload error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Extract patient data from uploaded files
app.post('/api/extract-patient-data', async (req, res) => {
  try {
    console.log('POST /api/extract-patient-data called. body keys:', Object.keys(req.body || {}));
    try {
      console.log('request body preview:', JSON.stringify(req.body || {}).slice(0, 2000));
    } catch (e) {
      console.warn('Could not stringify request body preview', e);
    }

    const { runId, files } = req.body || {};

    if (!runId || !files || !Array.isArray(files)) {
      console.error('Invalid request to /api/extract-patient-data. Missing runId or files array.', { runId, files });
      return res.status(400).json({ error: 'Missing runId or files array' });
    }

    const combinedPatientData = {
      demographics: { age: null, gender: "Unknown", weight: null, height: null, bmi: null },
      conditions: [],
      medications: [],
      labs: [],
      vitals: {},
      allergies: [],
      social_history: {},
      family_history: [],
      metadata: { sources: [], confidence: 0, extraction_date: new Date().toISOString() }
    };

    const filesProcessed = [];

    for (const fileInfo of files) {
      try {
        if (!fileInfo || !fileInfo.name) {
          console.warn('Skipping fileInfo with missing name', fileInfo);
          continue;
        }

        // If your codebase already provides a function to parse/process uploaded files, call it here.
        // This preserves existing behavior but adds safety/error handling around it.
        if (typeof processUploadedFile === 'function') {
          const extracted = await processUploadedFile(fileInfo);

          if (extracted) {
            if (extracted.demographics) {
              Object.assign(combinedPatientData.demographics, extracted.demographics);
            }

            ['conditions', 'medications', 'labs', 'allergies', 'family_history'].forEach((k) => {
              if (Array.isArray(extracted[k])) combinedPatientData[k] = combinedPatientData[k].concat(extracted[k]);
            });

            if (extracted.vitals) Object.assign(combinedPatientData.vitals, extracted.vitals);
            if (extracted.social_history) Object.assign(combinedPatientData.social_history, extracted.social_history);

            combinedPatientData.metadata.sources.push(fileInfo.name);
            filesProcessed.push(fileInfo.name);
          } else {
            console.warn('processUploadedFile returned no data for', fileInfo.name);
            combinedPatientData.metadata.sources.push(fileInfo.name);
            filesProcessed.push(fileInfo.name);
          }
        } else {
          // Fallback: keep minimal metadata so request does not fail if parsing function is missing
          console.warn('processUploadedFile not defined; skipping detailed parsing for', fileInfo.name);
          combinedPatientData.metadata.sources.push(fileInfo.name);
          filesProcessed.push(fileInfo.name);
        }
      } catch (fileError) {
        console.error(`Error processing file ${fileInfo && fileInfo.name}:`, fileError);
      }
    }

    // Attempt to generate virtual twin analysis if service exists
    let virtualTwinAnalysis = null;
    if (typeof geminiService !== 'undefined' && typeof geminiService.generateVirtualTwinAnalysis === 'function') {
      try {
        virtualTwinAnalysis = await geminiService.generateVirtualTwinAnalysis(combinedPatientData);
      } catch (vtErr) {
        console.error('virtual twin generation failed:', vtErr);
      }
    } else {
      console.warn('geminiService.generateVirtualTwinAnalysis not available');
    }

    // Attempt to update run in DB if service exists
    if (typeof databaseService !== 'undefined' && typeof databaseService.updateRun === 'function') {
      try {
        await databaseService.updateRun(runId, {
          extracted_patient_data: combinedPatientData,
          virtual_twin_analysis: virtualTwinAnalysis,
          status: 'patient_data_extracted'
        });
      } catch (dbErr) {
        console.error('databaseService.updateRun failed:', dbErr);
      }
    } else {
      console.warn('databaseService.updateRun not available; skipping DB update for runId', runId);
    }

    return res.json({
      success: true,
      runId,
      patientData: combinedPatientData,
      virtualTwinAnalysis,
      filesProcessedCount: filesProcessed.length
    });
  } catch (error) {
    console.error('Patient data extraction error:', error);
    if (error && error.stack) console.error(error.stack);
    return res.status(500).json({
      error: 'Patient data extraction failed',
      details: error && error.message ? error.message : String(error)
    });
  }
});

// Get run status and results
app.get('/api/runs/:id', async (req, res) => {
  try {
    const run = await databaseService.getRun(req.params.id);
    if (!run) {
      return res.status(404).json({ error: 'Run not found' });
    }
    res.json(run);
  } catch (error) {
    console.error('Get run error:', error);
    res.status(500).json({ error: error.message });
  }
});

// LLM Synopsis generation
app.post('/api/synopsis', async (req, res) => {
  try {
    const { runId, labData } = req.body;
    
    const synopsis = await geminiService.generateSynopsis(labData);
    
    // Update run with synopsis
    await databaseService.updateRun(runId, {
      synopsis,
      status: 'synopsis_complete'
    });

    res.json({ success: true, synopsis });
  } catch (error) {
    console.error('Synopsis error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Target protein determination
app.post('/api/targets', async (req, res) => {
  try {
    const { runId, conditions } = req.body;
    
    const targets = await alphafoldService.fetchTargets(conditions);
    
    await databaseService.updateRun(runId, {
      targets,
      status: 'targets_complete'
    });

    res.json({ success: true, targets });
  } catch (error) {
    console.error('Targets error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Quantum feature selection
app.post('/api/quantum/feature-select', async (req, res) => {
  try {
    const { runId, features } = req.body;
    
    const selectedFeatures = await quantumService.runQAOAFeatureSelection(features);
    
    await databaseService.updateRun(runId, {
      selected_features: selectedFeatures,
      status: 'features_selected'
    });

    res.json({ success: true, selectedFeatures });
  } catch (error) {
    console.error('Feature selection error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Molecule generation
app.post('/api/molecules/generate', async (req, res) => {
  try {
    const { runId, targets, constraints } = req.body;
    
    const molecules = await geminiService.generateMolecules(targets, constraints);
    
    await databaseService.updateRun(runId, {
      candidate_molecules: molecules,
      status: 'molecules_generated'
    });

    res.json({ success: true, molecules });
  } catch (error) {
    console.error('Molecule generation error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Quantum scoring (VQE)
app.post('/api/quantum/score', async (req, res) => {
  try {
    const { runId, molecules } = req.body;
    
    const scoredMolecules = await quantumService.runVQEScoring(molecules);
    
    await databaseService.updateRun(runId, {
      scored_molecules: scoredMolecules,
      status: 'molecules_scored'
    });

    res.json({ success: true, scoredMolecules });
  } catch (error) {
    console.error('Quantum scoring error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Virtual twin simulation
app.post('/api/twin/simulate', async (req, res) => {
  try {
    const { runId, molecules, patientData } = req.body;
    
    const simulations = await quantumService.runVirtualTwinSimulation(molecules, patientData);
    
    // Find best candidates (λ ≥ 0.8)
    const bestCandidates = simulations.filter(sim => sim.lambda >= 0.8);
    
    await databaseService.updateRun(runId, {
      simulations,
      best_candidates: bestCandidates,
      status: bestCandidates.length > 0 ? 'candidates_found' : 'no_viable_candidates'
    });

    res.json({ 
      success: true, 
      simulations,
      bestCandidates,
      viableCandidatesFound: bestCandidates.length > 0
    });
  } catch (error) {
    console.error('Twin simulation error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Enhanced chat interface for clinical and research queries
app.post('/api/chat', async (req, res) => {
  try {
    const { message, runId, context, chatType = 'research' } = req.body;
    
    // Get current run data for context if runId provided
    let runContext = null;
    if (runId) {
      try {
        runContext = await databaseService.getRun(runId);
      } catch (error) {
        console.warn(`Could not fetch run context for ${runId}:`, error.message);
      }
    }
    
    // Enhanced context with run data
    const enhancedContext = {
      ...context,
      runData: runContext,
      chatType,
      timestamp: new Date().toISOString()
    };
    
    const response = await geminiService.handleResearcherChat(message, runId, enhancedContext);
    
    // Store chat interaction in database if runId provided
    if (runId && runContext) {
      try {
        const chatHistory = runContext.chat_history || [];
        chatHistory.push({
          timestamp: new Date().toISOString(),
          type: chatType,
          message,
          response: response.text || response,
          context: enhancedContext
        });
        
        await databaseService.updateRun(runId, {
          chat_history: chatHistory,
          last_chat_interaction: new Date().toISOString()
        });
      } catch (error) {
        console.warn('Failed to store chat history:', error.message);
      }
    }
    
    res.json({ 
      success: true, 
      response,
      chatType,
      runId,
      contextUsed: !!runContext
    });
  } catch (error) {
    console.error('Chat error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Get chat history for a run
app.get('/api/chat/:runId/history', async (req, res) => {
  try {
    const { runId } = req.params;
    const run = await databaseService.getRun(runId);
    
    if (!run) {
      return res.status(404).json({ error: 'Run not found' });
    }
    
    res.json({
      success: true,
      chatHistory: run.chat_history || [],
      runId
    });
  } catch (error) {
    console.error('Chat history error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Clinical chat endpoint with specialized prompting
app.post('/api/chat/clinical', async (req, res) => {
  try {
    const { message, runId, patientData, context } = req.body;
    
    // Get run context
    let runContext = null;
    if (runId) {
      runContext = await databaseService.getRun(runId);
    }
    
    // Clinical-specific context
    const clinicalContext = {
      ...context,
      chatType: 'clinical',
      patientData,
      runData: runContext,
      clinicalFocus: true,
      timestamp: new Date().toISOString()
    };
    
    const response = await geminiService.handleClinicalChat(message, runId, clinicalContext);
    
    res.json({ 
      success: true, 
      response,
      chatType: 'clinical',
      runId
    });
  } catch (error) {
    console.error('Clinical chat error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Get all runs
app.get('/api/runs', async (req, res) => {
  try {
    const runs = await databaseService.getAllRuns();
    res.json(runs);
  } catch (error) {
    console.error('Get runs error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Async file processing function
async function processFilesAsync(runId, files) {
  try {
    // Extract data from uploaded files
    const extractedData = await fileProcessor.processFiles(files);
    
    // Update run with extracted data
    await databaseService.updateRun(runId, {
      extracted_data: extractedData,
      status: 'files_processed'
    });

    console.log(`Files processed for run ${runId}`);
  } catch (error) {
    console.error(`File processing error for run ${runId}:`, error);
    await databaseService.updateRun(runId, {
      status: 'error',
      error: error.message
    });
  }
}

// Error handling middleware
app.use((error, req, res, next) => {
  console.error('Server error:', error);
  res.status(500).json({ 
    error: 'Internal server error',
    message: error.message 
  });
});

app.listen(PORT, () => {
  console.log(`Q-VEDHA Backend server running on port ${PORT}`);
  console.log(`Environment: ${process.env.NODE_ENV || 'development'}`);
  console.log(`Gemini API: ${process.env.GEM ? 'Configured' : 'Not configured'}`);
  console.log(`IonQ API: ${process.env.IONQ ? 'Configured' : 'Not configured'}`);
});

module.exports = app;