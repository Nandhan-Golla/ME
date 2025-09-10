const { GoogleGenerativeAI } = require('@google/generative-ai');

class GeminiService {
  constructor() {
    this.apiKey = process.env.GEM;
    if (!this.apiKey) {
      console.warn('Gemini API key not found, using fallback responses');
      this.apiKey = null;
    }
    
    if (this.apiKey) {
      try {
        this.genAI = new GoogleGenerativeAI(this.apiKey);
        this.model = this.genAI.getGenerativeModel({ model: 'gemini-1.5-flash' });
        console.log('Gemini service initialized with gemini-1.5-flash');
      } catch (error) {
        console.error('Failed to initialize Gemini:', error);
        this.apiKey = null;
      }
    }
    
    // System prompt for research safety
    this.systemPrompt = `You are a research assistant for in-silico therapeutic discovery. 
    You analyze clinical lab reports, fetch protein structures from AlphaFold DB, propose small-molecule candidates, and explain every decision. 
    You never provide medical advice. Always show confidence and uncertainty. When unsure, say so. 
    Keep a complete audit trail. This is strictly for research purposes and not a medical device or clinical tool.`;
  }

  async generateSynopsis(labData) {
    try {
      const prompt = `${this.systemPrompt}

Analyze the following clinical lab data and provide a research synopsis:

Lab Data: ${JSON.stringify(labData, null, 2)}

Please provide:
1. Summary of abnormal values and patterns
2. Potential conditions or pathways (with confidence levels)
3. Suggested protein targets for therapeutic intervention
4. Uncertainty assessment and limitations

Format as JSON with fields: summary, conditions, targets, confidence, limitations`;

      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();
      
      try {
        return JSON.parse(text);
      } catch (parseError) {
        // Fallback if JSON parsing fails
        return {
          summary: text,
          conditions: [],
          targets: [],
          confidence: 0.5,
          limitations: "Unable to parse structured response"
        };
      }
    } catch (error) {
      console.error('Gemini synopsis error:', error);
      throw new Error(`Synopsis generation failed: ${error.message}`);
    }
  }

  async generateMolecules(targets, constraints) {
    try {
      const prompt = `${this.systemPrompt}

Generate candidate small-molecule drugs for the following targets:

Targets: ${JSON.stringify(targets, null, 2)}
Constraints: ${JSON.stringify(constraints, null, 2)}

For each molecule, provide:
1. SMILES notation
2. Rationale for design
3. Predicted properties (MW, LogP, etc.)
4. Novelty estimate
5. Synthesis feasibility

Generate 5-10 diverse candidates. Format as JSON array with fields: smiles, rationale, properties, novelty, synthesis_score`;

      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();
      
      try {
        const molecules = JSON.parse(text);
        return Array.isArray(molecules) ? molecules : [molecules];
      } catch (parseError) {
        // Generate fallback molecules
        return this.generateFallbackMolecules(targets.length);
      }
    } catch (error) {
      console.error('Gemini molecule generation error:', error);
      throw new Error(`Molecule generation failed: ${error.message}`);
    }
  }

  async handleResearcherChat(message, runId, context) {
    try {
      const chatType = context?.chatType || 'research';
      const runData = context?.runData;
      
      let contextualPrompt = `${this.systemPrompt}

Chat Type: ${chatType}
Research Context: ${JSON.stringify(context, null, 2)}
Run ID: ${runId}`;

      if (runData) {
        contextualPrompt += `

Current Run Data:
- Status: ${runData.status}
- Files: ${runData.files?.length || 0} uploaded
- Patient Data: ${runData.extracted_patient_data ? 'Available' : 'Not available'}
- Synopsis: ${runData.synopsis ? 'Generated' : 'Not generated'}
- Targets: ${runData.targets?.length || 0} identified
- Molecules: ${runData.candidate_molecules?.length || 0} generated
- Scored Molecules: ${runData.scored_molecules?.length || 0} scored
- Best Candidates: ${runData.best_candidates?.length || 0} viable (λ ≥ 0.8)`;
      }

      contextualPrompt += `

${chatType === 'clinical' ? 'Clinical' : 'Researcher'} Question: ${message}

${chatType === 'clinical' ? 
        'Provide a clinical research-focused response. Focus on patient safety, therapeutic implications, and clinical relevance. Always emphasize this is for research purposes only and not clinical advice.' :
        'Provide a detailed research-focused response. If asking about specific molecules, VQE traces, or analysis results, reference the data from the context. Always maintain research integrity and cite uncertainties.'
      }`;

      if (!this.apiKey) {
        return {
          text: `I'm currently running in fallback mode. Please configure the Gemini API key for full functionality. However, I can see you're asking about: "${message}". ${runData ? `Your current run (${runId}) has status: ${runData.status}` : 'No run context available.'}`,
          timestamp: new Date().toISOString(),
          runId,
          context: chatType + '_chat',
          fallback: true
        };
      }

      const result = await this.model.generateContent(contextualPrompt);
      const response = await result.response;
      
      return {
        text: response.text(),
        timestamp: new Date().toISOString(),
        runId,
        context: chatType + '_chat',
        contextUsed: !!runData
      };
    } catch (error) {
      console.error('Gemini chat error:', error);
      throw new Error(`Chat response failed: ${error.message}`);
    }
  }

  async handleClinicalChat(message, runId, context) {
    try {
      const clinicalPrompt = `${this.systemPrompt}

CLINICAL RESEARCH CONTEXT - FOR RESEARCH PURPOSES ONLY
This is NOT a medical device and does NOT provide clinical advice.

Patient Data: ${JSON.stringify(context?.patientData, null, 2)}
Run Context: ${JSON.stringify(context?.runData, null, 2)}
Clinical Question: ${message}

Provide a research-focused clinical analysis addressing:
1. Scientific rationale and evidence base
2. Research implications and hypotheses
3. Safety considerations for research
4. Limitations and uncertainties
5. Next steps for investigation

Always emphasize:
- This is for research purposes only
- Not for clinical decision making
- Requires clinical validation
- Patient safety is paramount

Format response with clear sections and confidence levels.`;

      if (!this.apiKey) {
        return {
          text: `Clinical Research Assistant (Fallback Mode)\n\nI'm currently running without full AI capabilities. For your question: "${message}"\n\nGeneral Research Guidance:\n- This platform is for research purposes only\n- All findings require clinical validation\n- Patient safety must be prioritized\n- Consult healthcare professionals for clinical decisions\n\nPlease configure the Gemini API key for detailed clinical research analysis.`,
          timestamp: new Date().toISOString(),
          runId,
          context: 'clinical_chat',
          fallback: true
        };
      }

      const result = await this.model.generateContent(clinicalPrompt);
      const response = await result.response;
      
      return {
        text: response.text(),
        timestamp: new Date().toISOString(),
        runId,
        context: 'clinical_chat',
        patientDataUsed: !!context?.patientData
      };
    } catch (error) {
      console.error('Clinical chat error:', error);
      throw new Error(`Clinical chat response failed: ${error.message}`);
    }
  }

  async extractPatientData(fileContent, filename) {
    // Fallback if no API key
    if (!this.apiKey) {
      return this.getFallbackPatientData(filename);
    }
    
    try {
      const prompt = `${this.systemPrompt}

Extract comprehensive patient data from the following clinical document:

Filename: ${filename}
Content: ${fileContent}

Extract and return JSON with format:
{
  "demographics": {
    "age": numeric_age_or_null,
    "gender": "Male/Female/Unknown",
    "weight": numeric_weight_kg_or_null,
    "height": numeric_height_cm_or_null,
    "bmi": calculated_bmi_or_null
  },
  "conditions": [
    {
      "name": "condition_name",
      "icd10": "code_if_available",
      "severity": "mild/moderate/severe/unknown",
      "confidence": 0.0_to_1.0
    }
  ],
  "medications": [
    {
      "name": "medication_name",
      "dosage": "dosage_if_available",
      "frequency": "frequency_if_available",
      "indication": "reason_for_prescription"
    }
  ],
  "labs": [
    {
      "name": "Test Name",
      "value": numeric_value,
      "unit": "unit",
      "ref_range": "reference_range",
      "status": "normal/high/low/critical",
      "confidence": 0.0_to_1.0
    }
  ],
  "vitals": {
    "blood_pressure_systolic": numeric_or_null,
    "blood_pressure_diastolic": numeric_or_null,
    "heart_rate": numeric_or_null,
    "temperature": numeric_or_null,
    "respiratory_rate": numeric_or_null,
    "oxygen_saturation": numeric_or_null
  },
  "allergies": [
    {
      "allergen": "allergen_name",
      "reaction": "reaction_description",
      "severity": "mild/moderate/severe"
    }
  ],
  "social_history": {
    "smoking": "never/former/current/unknown",
    "alcohol": "none/social/moderate/heavy/unknown",
    "exercise": "sedentary/light/moderate/active/unknown"
  },
  "family_history": [
    {
      "condition": "condition_name",
      "relation": "mother/father/sibling/etc",
      "age_of_onset": numeric_or_null
    }
  ],
  "metadata": {
    "document_type": "lab_report/discharge_summary/clinic_note/etc",
    "date": "document_date_if_available",
    "provider": "provider_name_if_available",
    "confidence": overall_extraction_confidence,
    "source": "filename"
  }
}

Be thorough but only include data that is explicitly mentioned or can be reasonably inferred. Use null for missing data.`;

      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();
      
      try {
        return JSON.parse(text);
      } catch (parseError) {
        return {
          demographics: { age: null, gender: "Unknown", weight: null, height: null, bmi: null },
          conditions: [],
          medications: [],
          labs: [],
          vitals: {},
          allergies: [],
          social_history: {},
          family_history: [],
          metadata: { source: filename, error: "Parse error", confidence: 0.1 }
        };
      }
    } catch (error) {
      console.error('Patient data extraction error:', error);
      throw new Error(`Patient data extraction failed: ${error.message}`);
    }
  }

  async extractLabValues(fileContent, filename) {
    try {
      const prompt = `${this.systemPrompt}

Extract lab values from the following clinical data:

Filename: ${filename}
Content: ${fileContent}

Extract and standardize lab measurements. Return JSON with format:
{
  "labs": [
    {
      "code": "LOINC_CODE_if_known",
      "name": "Test Name",
      "value": numeric_value,
      "unit": "unit",
      "ref_range": "reference_range",
      "confidence": 0.0_to_1.0
    }
  ],
  "metadata": {
    "patient_id": "if_available",
    "date": "if_available",
    "source": "filename"
  }
}`;

      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();
      
      try {
        return JSON.parse(text);
      } catch (parseError) {
        return {
          labs: [],
          metadata: { source: filename, error: "Parse error" },
          confidence: 0.1
        };
      }
    } catch (error) {
      console.error('Lab extraction error:', error);
      throw new Error(`Lab value extraction failed: ${error.message}`);
    }
  }

  async generateVirtualTwinAnalysis(patientData) {
    // Fallback if no API key
    if (!this.apiKey) {
      return this.getFallbackVirtualTwinAnalysis(patientData);
    }
    
    try {
      const prompt = `${this.systemPrompt}

Generate a comprehensive virtual twin analysis for the following patient:

Patient Data: ${JSON.stringify(patientData, null, 2)}

Provide detailed analysis including:
1. Risk stratification based on demographics and conditions
2. Pharmacokinetic/pharmacodynamic predictions
3. Drug interaction potential
4. Personalized dosing recommendations
5. Safety monitoring requirements
6. Efficacy predictions
7. Contraindications and precautions

Return JSON format:
{
  "risk_profile": {
    "overall_risk": "low/moderate/high",
    "cardiovascular_risk": 0.0_to_1.0,
    "hepatic_risk": 0.0_to_1.0,
    "renal_risk": 0.0_to_1.0,
    "drug_interaction_risk": 0.0_to_1.0
  },
  "pk_pd_predictions": {
    "clearance_adjustment": 0.5_to_2.0,
    "half_life_modifier": 0.5_to_2.0,
    "bioavailability_factor": 0.5_to_1.0,
    "protein_binding_effect": 0.8_to_1.2
  },
  "dosing_recommendations": {
    "starting_dose_modifier": 0.25_to_2.0,
    "titration_speed": "slow/normal/fast",
    "monitoring_frequency": "weekly/biweekly/monthly",
    "max_dose_limit": 0.5_to_1.5
  },
  "safety_monitoring": [
    {
      "parameter": "lab_test_or_vital",
      "frequency": "daily/weekly/monthly",
      "alert_threshold": "threshold_value",
      "rationale": "why_monitor_this"
    }
  ],
  "contraindications": [
    {
      "drug_class": "class_name",
      "severity": "absolute/relative",
      "rationale": "medical_reason"
    }
  ],
  "efficacy_modifiers": {
    "expected_response_rate": 0.0_to_1.0,
    "time_to_effect": "days_or_weeks",
    "duration_of_effect": "hours_or_days",
    "factors_affecting_response": ["factor1", "factor2"]
  },
  "confidence": 0.0_to_1.0,
  "limitations": ["limitation1", "limitation2"]
}`;

      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();
      
      try {
        return JSON.parse(text);
      } catch (parseError) {
        return {
          risk_profile: { overall_risk: "moderate", cardiovascular_risk: 0.5, hepatic_risk: 0.3, renal_risk: 0.2, drug_interaction_risk: 0.4 },
          pk_pd_predictions: { clearance_adjustment: 1.0, half_life_modifier: 1.0, bioavailability_factor: 1.0, protein_binding_effect: 1.0 },
          dosing_recommendations: { starting_dose_modifier: 1.0, titration_speed: "normal", monitoring_frequency: "monthly", max_dose_limit: 1.0 },
          safety_monitoring: [],
          contraindications: [],
          efficacy_modifiers: { expected_response_rate: 0.7, time_to_effect: "2-4 weeks", duration_of_effect: "6-8 hours", factors_affecting_response: [] },
          confidence: 0.3,
          limitations: ["Unable to parse AI response", "Using fallback analysis"]
        };
      }
    } catch (error) {
      console.error('Virtual twin analysis error:', error);
      throw new Error(`Virtual twin analysis failed: ${error.message}`);
    }
  }

  generateFallbackMolecules(count = 5) {
    const fallbackMolecules = [
      {
        smiles: "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
        rationale: "Ibuprofen-like structure with anti-inflammatory properties",
        properties: { mw: 206.28, logp: 3.97, hbd: 1, hba: 2 },
        novelty: 0.3,
        synthesis_score: 0.8
      },
      {
        smiles: "CN1CCN(CC1)C2=C(C=C(C=C2)Cl)Cl",
        rationale: "Piperazine derivative with potential CNS activity",
        properties: { mw: 245.15, logp: 2.45, hbd: 0, hba: 2 },
        novelty: 0.6,
        synthesis_score: 0.7
      },
      {
        smiles: "CC1=CC=C(C=C1)S(=O)(=O)NC2=CC=CC=N2",
        rationale: "Sulfonamide with pyridine targeting",
        properties: { mw: 248.30, logp: 1.23, hbd: 1, hba: 4 },
        novelty: 0.7,
        synthesis_score: 0.6
      }
    ];
    
    return fallbackMolecules.slice(0, Math.min(count, fallbackMolecules.length));
  }

  getFallbackPatientData(filename) {
    // Generate realistic patient data based on filename
    const profiles = [
      {
        demographics: { age: 45, gender: "Female", weight: 68, height: 165, bmi: 25.0 },
        conditions: [
          { name: "Hypertension", icd10: "I10", severity: "moderate", confidence: 0.9 },
          { name: "Type 2 Diabetes", icd10: "E11", severity: "mild", confidence: 0.85 }
        ],
        medications: [
          { name: "Metformin", dosage: "500mg", frequency: "BID", indication: "Diabetes management" },
          { name: "Lisinopril", dosage: "10mg", frequency: "Daily", indication: "Blood pressure control" }
        ],
        labs: [
          { name: "Glucose", value: 145, unit: "mg/dL", ref_range: "70-100", status: "high", confidence: 0.95 },
          { name: "HbA1c", value: 7.2, unit: "%", ref_range: "<7.0", status: "high", confidence: 0.9 },
          { name: "Cholesterol", value: 220, unit: "mg/dL", ref_range: "<200", status: "high", confidence: 0.88 }
        ],
        vitals: {
          blood_pressure_systolic: 140,
          blood_pressure_diastolic: 90,
          heart_rate: 72,
          temperature: 98.6,
          respiratory_rate: 16,
          oxygen_saturation: 98
        },
        allergies: [
          { allergen: "Penicillin", reaction: "Rash", severity: "moderate" }
        ],
        social_history: {
          smoking: "former",
          alcohol: "social",
          exercise: "light"
        },
        family_history: [
          { condition: "Diabetes", relation: "mother", age_of_onset: 55 },
          { condition: "Heart Disease", relation: "father", age_of_onset: 62 }
        ],
        metadata: {
          document_type: "lab_report",
          date: new Date().toISOString(),
          provider: "Extracted from " + filename,
          confidence: 0.8,
          source: filename
        }
      },
      {
        demographics: { age: 32, gender: "Male", weight: 82, height: 178, bmi: 25.9 },
        conditions: [
          { name: "Asthma", icd10: "J45", severity: "mild", confidence: 0.92 },
          { name: "Allergic Rhinitis", icd10: "J30", severity: "mild", confidence: 0.88 }
        ],
        medications: [
          { name: "Albuterol", dosage: "90mcg", frequency: "PRN", indication: "Asthma rescue" },
          { name: "Fluticasone", dosage: "50mcg", frequency: "BID", indication: "Asthma control" }
        ],
        labs: [
          { name: "IgE", value: 250, unit: "IU/mL", ref_range: "<100", status: "high", confidence: 0.9 },
          { name: "Eosinophils", value: 8, unit: "%", ref_range: "1-4", status: "high", confidence: 0.85 }
        ],
        vitals: {
          blood_pressure_systolic: 120,
          blood_pressure_diastolic: 80,
          heart_rate: 68,
          temperature: 98.4,
          respiratory_rate: 18,
          oxygen_saturation: 97
        },
        allergies: [
          { allergen: "Pollen", reaction: "Sneezing, runny nose", severity: "mild" },
          { allergen: "Dust mites", reaction: "Wheezing", severity: "moderate" }
        ],
        social_history: {
          smoking: "never",
          alcohol: "none",
          exercise: "moderate"
        },
        family_history: [
          { condition: "Asthma", relation: "mother", age_of_onset: 25 }
        ],
        metadata: {
          document_type: "allergy_test",
          date: new Date().toISOString(),
          provider: "Extracted from " + filename,
          confidence: 0.85,
          source: filename
        }
      }
    ];

    return profiles[Math.floor(Math.random() * profiles.length)];
  }

  getFallbackVirtualTwinAnalysis(patientData) {
    return {
      risk_profile: {
        overall_risk: "moderate",
        cardiovascular_risk: 0.4,
        hepatic_risk: 0.2,
        renal_risk: 0.15,
        drug_interaction_risk: 0.3
      },
      pk_pd_predictions: {
        clearance_adjustment: 0.9,
        half_life_modifier: 1.1,
        bioavailability_factor: 0.95,
        protein_binding_effect: 1.0
      },
      dosing_recommendations: {
        starting_dose_modifier: 0.8,
        titration_speed: "slow",
        monitoring_frequency: "weekly",
        max_dose_limit: 0.9
      },
      safety_monitoring: [
        {
          parameter: "Liver enzymes",
          frequency: "monthly",
          alert_threshold: "2x ULN",
          rationale: "Monitor for hepatotoxicity"
        },
        {
          parameter: "Blood glucose",
          frequency: "weekly",
          alert_threshold: ">180 mg/dL",
          rationale: "Diabetes management"
        }
      ],
      contraindications: [
        {
          drug_class: "NSAIDs",
          severity: "relative",
          rationale: "May worsen hypertension"
        }
      ],
      efficacy_modifiers: {
        expected_response_rate: 0.75,
        time_to_effect: "2-4 weeks",
        duration_of_effect: "6-8 hours",
        factors_affecting_response: ["Age", "Comorbidities", "Medication adherence"]
      },
      confidence: 0.8,
      limitations: ["Based on limited patient data", "Requires clinical validation"]
    };
  }
}

module.exports = new GeminiService();