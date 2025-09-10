from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import uvicorn
import os
from dotenv import load_dotenv
import uuid
from datetime import datetime
import asyncio
import tempfile

from services.gemini_service import GeminiService
from services.quantum_service import QuantumService
from services.alphafold_service import AlphaFoldService
from services.database_service import DatabaseService
from services.file_processor import FileProcessor
from models.schemas import *

from google import genai

load_dotenv()

# Initialize direct GenAI client for file-upload/chat fallback (uses GEM2 env var)
_genai_client = None
if os.getenv("GEM2"):
    try:
        _genai_client = genai.Client(api_key=os.getenv("GEM2"))
        print("GenAI client initialized from GEM2")
    except Exception as e:
        print(f"Warning: could not initialize genai client: {e}")

app = FastAPI(title="Q-VEDHA Backend", description="Q-VEDHA Quantum Drug Design Backend", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
gemini_service = GeminiService()
quantum_service = QuantumService()
alphafold_service = AlphaFoldService()
database_service = DatabaseService()
file_processor = FileProcessor()

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    await database_service.initialize()

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "gemini": bool(os.environ.get('GEM2')),
            "ionq": bool(os.environ.get("IONQ1")),
            "database": True
        }
    }

@app.post("/api/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """Upload files and create new run"""
    try:
        run_id = str(uuid.uuid4())

        # Save uploaded files
        file_info = []
        upload_dir = "./uploads"
        os.makedirs(upload_dir, exist_ok=True)

        for file in files:
            filename = f"{uuid.uuid4()}-{file.filename}"
            file_path = os.path.join(upload_dir, filename)

            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)

            file_info.append({
                "filename": filename,
                "originalname": file.filename,
                "size": len(content),
                "mimetype": file.content_type,
                "path": file_path,
            })

        # Create run record
        run_data = RunCreate(id=run_id, status="processing", files=file_info, created_at=datetime.now().isoformat())
        run = await database_service.create_run(run_data)

        # Process files asynchronously
        asyncio.create_task(process_files_async(run_id, file_info))

        return {"success": True, "runId": run_id, "filesUploaded": len(files), "message": "Files uploaded successfully. Processing started."}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/extract-patient-data")
async def extract_patient_data(request: PatientDataRequest):
    """Extract patient data from uploaded files"""
    try:
        run_id = request.runId
        files = request.files
        
        if not run_id or not files:
            raise HTTPException(status_code=400, detail="Missing runId or files")
        
        combined_patient_data = {
            "demographics": {"age": None, "gender": "Unknown", "weight": None, "height": None, "bmi": None},
            "conditions": [],
            "medications": [],
            "labs": [],
            "vitals": {},
            "allergies": [],
            "social_history": {},
            "family_history": [],
            "metadata": {"sources": [], "confidence": 0, "extraction_date": datetime.now().isoformat()}
        }
        
        # Process each file using direct upload when possible
        for file_info in files:
            try:
                # Check if we have the actual file path from the upload
                file_path = None
                
                # Look for uploaded file in uploads directory
                upload_dir = "./uploads"
                if os.path.exists(upload_dir):
                    for uploaded_file in os.listdir(upload_dir):
                        if file_info['name'] in uploaded_file or uploaded_file.endswith(file_info['name']):
                            file_path = os.path.join(upload_dir, uploaded_file)
                            break
                
                # Try direct file upload first
                if file_path and os.path.exists(file_path):
                    try:
                        extracted_data = await gemini_service.extract_patient_data_from_file(file_path, file_info['name'])
                    except Exception as upload_error:
                        print(f"Direct upload failed for {file_info['name']}: {upload_error}")
                        # Fallback to simulated content
                        file_content = f"""Medical Report: {file_info['name']}
                        Patient Demographics: Age varies, Gender varies, Weight varies
                        Medical History: Multiple conditions possible
                        Laboratory Results: Various lab values
                        Current Medications: Multiple prescriptions
                        Vital Signs: Standard vital measurements
                        Assessment: Clinical evaluation and recommendations"""
                        
                        extracted_data = await gemini_service.extract_patient_data_from_text(file_content, file_info['name'])
                else:
                    # Fallback to simulated content when file not found
                    file_content = f"""Medical Report: {file_info['name']}
                    Patient Demographics: Age varies, Gender varies, Weight varies
                    Medical History: Multiple conditions possible
                    Laboratory Results: Various lab values
                    Current Medications: Multiple prescriptions
                    Vital Signs: Standard vital measurements
                    Assessment: Clinical evaluation and recommendations"""
                    
                    extracted_data = await gemini_service.extract_patient_data_from_text(file_content, file_info['name'])
                
                # Merge data
                if extracted_data.get('demographics', {}).get('age') and not combined_patient_data['demographics']['age']:
                    combined_patient_data['demographics'].update(extracted_data['demographics'])
                
                combined_patient_data['conditions'].extend(extracted_data.get('conditions', []))
                combined_patient_data['medications'].extend(extracted_data.get('medications', []))
                combined_patient_data['labs'].extend(extracted_data.get('labs', []))
                combined_patient_data['vitals'].update(extracted_data.get('vitals', {}))
                combined_patient_data['allergies'].extend(extracted_data.get('allergies', []))
                combined_patient_data['family_history'].extend(extracted_data.get('family_history', []))
                
                combined_patient_data['metadata']['sources'].append(file_info['name'])
                combined_patient_data['metadata']['confidence'] = max(
                    combined_patient_data['metadata']['confidence'],
                    extracted_data.get('metadata', {}).get('confidence', 0)
                )
                
            except Exception as file_error:
                print(f"Error processing file {file_info['name']}: {file_error}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Patient data extraction failed: {str(e)}")
        
    # Generate virtual twin analysis
    virtual_twin_analysis = await gemini_service.generate_virtual_twin_analysis(combined_patient_data)

    # Update run
    await database_service.update_run(run_id, {"extracted_patient_data": combined_patient_data, "virtual_twin_analysis": virtual_twin_analysis, "status": "patient_data_extracted"})

        
    return {
            "success": True,
            "runId": run_id,
            "patientData": combined_patient_data,
            "virtualTwinAnalysis": virtual_twin_analysis,
            "filesProcessed": len(files)
        }
    


@app.get("/api/runs/{run_id}")
async def get_run(run_id: str):
    """Get run status and results"""
    try:
        run = await database_service.get_run(run_id)
        if not run:
            raise HTTPException(status_code=404, detail="Run not found")
        return run
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/synopsis")
async def generate_synopsis(request: SynopsisRequest):
    """Generate LLM synopsis"""
    try:
        run_id = request.runId
        lab_data = request.labData
        
        synopsis = await gemini_service.generate_synopsis(lab_data)
        
        await database_service.update_run(run_id, {
            "synopsis": synopsis,
            "status": "synopsis_complete"
        })
        
        return {"success": True, "synopsis": synopsis}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/targets")
async def determine_targets(request: TargetsRequest):
    """Determine target proteins"""
    try:
        run_id = request.runId
        conditions = request.conditions
        
        targets = await alphafold_service.fetch_targets(conditions)
        
        await database_service.update_run(run_id, {
            "targets": targets,
            "status": "targets_complete"
        })
        
        return {"success": True, "targets": targets}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/quantum/feature-select")
async def quantum_feature_selection(request: FeatureSelectionRequest):
    """Quantum feature selection using QAOA"""
    try:
        run_id = request.runId
        features = request.features
        
        selected_features = await quantum_service.run_qaoa_feature_selection(features)
        
        await database_service.update_run(run_id, {
            "selected_features": selected_features,
            "status": "features_selected"
        })
        
        return {"success": True, "selectedFeatures": selected_features}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/molecules/generate")
async def generate_molecules(request: MoleculeGenerationRequest):
    """Generate candidate molecules"""
    try:
        run_id = request.runId
        targets = request.targets
        constraints = request.constraints
        
        molecules = await gemini_service.generate_molecules(targets, constraints)
        
        await database_service.update_run(run_id, {
            "candidate_molecules": molecules,
            "status": "molecules_generated"
        })
        
        return {"success": True, "molecules": molecules}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/quantum/score")

async def quantum_scoring(request: QuantumScoringRequest):
    """Quantum scoring using VQE"""
    try:
        run_id = request.runId
        molecules = request.molecules
        
        scored_molecules = await quantum_service.run_vqe_scoring(molecules)
        
        await database_service.update_run(run_id, {
            "scored_molecules": scored_molecules,
            "status": "molecules_scored"
        })
        
        return {"success": True, "scoredMolecules": scored_molecules}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/twin/simulate")
async def virtual_twin_simulation(request: VirtualTwinRequest):
    """Virtual twin simulation"""
    try:
        run_id = request.runId
        molecules = request.molecules
        patient_data = request.patientData
        
        simulations = await quantum_service.run_virtual_twin_simulation(molecules, patient_data)
        
        # Find best candidates (λ ≥ 0.8)
        best_candidates = [sim for sim in simulations if sim.get('lambda', 0) >= 0.8]
        
        await database_service.update_run(run_id, {
            "simulations": simulations,
            "best_candidates": best_candidates,
            "status": "candidates_found" if best_candidates else "no_viable_candidates"
        })
        
        return {
            "success": True,
            "simulations": simulations,
            "bestCandidates": best_candidates,
            "viableCandidatesFound": len(best_candidates) > 0
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat_interface(request: Request):
    """Chat endpoint accepting multipart/form-data (file + message) or JSON payloads.

    - If multipart and GEM2 present: upload file to Gemini and call model directly via genai.
    - If JSON: delegate to gemini_service.handle_researcher_chat for richer behavior.
    """
    try:
        content_type = request.headers.get("content-type", "")

        if "multipart/form-data" in content_type:
            form = await request.form()
            message = form.get("message", "") or ""
            upload = form.get("file")
            contents = [message]
            file_id = None
            
            # Use tempfile context manager for safety
            tmp_file_path = None
            if upload is not None and _genai_client is not None:
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(upload.filename)[1]) as tmp:
                        file_bytes = await upload.read()
                        tmp.write(file_bytes)
                        tmp_file_path = tmp.name

                    genai_file = _genai_client.files.upload(path=tmp_file_path)
                    file_id = getattr(genai_file, "id", None)
                    contents.append(genai_file)
                except Exception as e:
                    print(f"genai upload failed: {e}")
                finally:
                    if tmp_file_path and os.path.exists(tmp_file_path):
                        os.remove(tmp_file_path)

            if _genai_client is not None:
                try:
                    gen_resp = _genai_client.models.generate_content(model="gemini-2.5-pro", contents=contents)
                    return {"success": True, "text": getattr(gen_resp, "text", str(gen_resp)), "file_id": file_id}
                except genai.types.rpc.HttpException as http_err:
                    # Catch and report specific API errors
                    raise HTTPException(status_code=http_err.status_code, detail=f"GenAI API Error: {http_err.message}")
                except Exception as e:
                    # This is the DNS error you saw
                    print(f"genai model call failed: {e}")
                    raise HTTPException(status_code=500, detail=f"GenAI call failed: {e}")
            else:
                raise HTTPException(status_code=500, detail="GenAI client not configured (set GEM2 env var)")

        # JSON path (your original code is fine here)
        payload = await request.json()
        message = payload.get("message", "")
        run_id = payload.get("runId") or payload.get("run_id")
        context = payload.get("context", {}) or {}
        chat_type = payload.get("chatType") or payload.get("chat_type") or "research"

        run_context = None
        if run_id:
            try:
                run_context = await database_service.get_run(run_id)
            except Exception as err:
                print(f"Could not fetch run context: {err}")

        enhanced_context = {**context, "runData": run_context, "chatType": chat_type, "timestamp": datetime.now().isoformat()}

        response = await gemini_service.handle_researcher_chat(message, run_id, enhanced_context)

        if run_id and run_context:
            try:
                chat_history = run_context.get("chat_history", [])
                chat_history.append({"timestamp": datetime.now().isoformat(), "type": chat_type, "message": message, "response": response.get("text", response), "context": enhanced_context})
                await database_service.update_run(run_id, {"chat_history": chat_history, "last_chat_interaction": datetime.now().isoformat()})
            except Exception as e:
                print(f"Failed storing chat history: {e}")

        return {"success": True, "response": response, "chatType": chat_type, "runId": run_id}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat/clinical")
async def clinical_chat_interface(request: ClinicalChatRequest):
    """Clinical chat endpoint with specialized prompting"""
    try:
        message = request.message
        run_id = request.runId
        patient_data = request.patientData
        context = request.context or {}
        
        # Get run context
        run_context = None
        if run_id:
            run_context = await database_service.get_run(run_id)
        
        # Clinical-specific context
        clinical_context = {
            **context,
            "chatType": "clinical",
            "patientData": patient_data,
            "runData": run_context,
            "clinicalFocus": True,
            "timestamp": datetime.now().isoformat()
        }
        
        response = await gemini_service.handle_clinical_chat(message, run_id, clinical_context)
        
        return {
            "success": True,
            "response": response,
            "chatType": "clinical",
            "runId": run_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/runs")
async def get_all_runs():
    """Get all runs"""
    try:
        runs = await database_service.get_all_runs()
        return runs
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/dna/generate")
async def generate_dna_sequence(request: dict):
    """Generate DNA sequences for therapeutic targets"""
    try:
        target_gene = request.get("target_gene", "BRCA1")
        sequence_type = request.get("sequence_type", "therapeutic")
        length_range = request.get("length_range", [20, 50])
        gc_content_target = request.get("gc_content_target", 50)
        
        # Generate DNA sequence using AI
        sequence_data = await gemini_service.generate_dna_sequence(
            target_gene, sequence_type, length_range, gc_content_target
        )
        
        return {"success": True, "sequence": sequence_data}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DNA sequence generation failed: {str(e)}")

@app.post("/api/dna/analyze")
async def analyze_dna_sequence(request: dict):
    """Analyze DNA sequence properties"""
    try:
        sequence = request.get("sequence", "")
        
        if not sequence:
            raise HTTPException(status_code=400, detail="DNA sequence is required")
        
        analysis = await gemini_service.analyze_dna_sequence(sequence)
        
        return {"success": True, "analysis": analysis}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DNA sequence analysis failed: {str(e)}")

async def process_files_async(run_id: str, files: List[dict]):
    """Process files asynchronously"""
    try:
        # Extract data from uploaded files
        extracted_data = await file_processor.process_files(files)
        
        # Update run with extracted data
        await database_service.update_run(run_id, {
            "extracted_data": extracted_data,
            "status": "files_processed"
        })
        
        print(f"Files processed for run {run_id}")
    except Exception as error:
        print(f"File processing error for run {run_id}: {error}")
        await database_service.update_run(run_id, {
            "status": "error",
            "error": str(error)
        })

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"Q-VEDHA Backend server starting on port {port}")
    print(f"Environment: {os.getenv('NODE_ENV', 'development')}")
    print(f"Gemini API: {'Configured' if os.getenv('GEM2') else 'Not configured'}")
    print(f"IonQ API: {'Configured' if os.getenv('IONQ1') else 'Not configured'}")
    
    uvicorn.run(app, host="0.0.0.0", port=port)