from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

class FileInfo(BaseModel):
    name: str
    size: int
    type: str
    lastModified: Optional[int] = None

class PatientDataRequest(BaseModel):
    runId: str
    files: List[FileInfo]

class SynopsisRequest(BaseModel):
    runId: str
    labData: Dict[str, Any]

class TargetsRequest(BaseModel):
    runId: str
    conditions: List[Dict[str, Any]]

class FeatureSelectionRequest(BaseModel):
    runId: str
    features: List[Dict[str, Any]]

class MoleculeGenerationRequest(BaseModel):
    runId: str
    targets: List[Dict[str, Any]]
    constraints: Dict[str, Any]

class QuantumScoringRequest(BaseModel):
    runId: str
    molecules: List[Dict[str, Any]]

class VirtualTwinRequest(BaseModel):
    runId: str
    molecules: List[Dict[str, Any]]
    patientData: Dict[str, Any]

class ChatRequest(BaseModel):
    message: str
    runId: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    chatType: Optional[str] = "research"

class ClinicalChatRequest(BaseModel):
    message: str
    runId: Optional[str] = None
    patientData: Optional[Dict[str, Any]] = None
    context: Optional[Dict[str, Any]] = None

class RunCreate(BaseModel):
    id: str
    status: str
    files: List[Dict[str, Any]]
    created_at: str

class RunUpdate(BaseModel):
    status: Optional[str] = None
    extracted_data: Optional[Dict[str, Any]] = None
    synopsis: Optional[Dict[str, Any]] = None
    targets: Optional[List[Dict[str, Any]]] = None
    selected_features: Optional[List[Dict[str, Any]]] = None
    candidate_molecules: Optional[List[Dict[str, Any]]] = None
    scored_molecules: Optional[List[Dict[str, Any]]] = None
    simulations: Optional[List[Dict[str, Any]]] = None
    best_candidates: Optional[List[Dict[str, Any]]] = None
    error: Optional[str] = None
    extracted_patient_data: Optional[Dict[str, Any]] = None
    virtual_twin_analysis: Optional[Dict[str, Any]] = None
    chat_history: Optional[List[Dict[str, Any]]] = None
    last_chat_interaction: Optional[str] = None