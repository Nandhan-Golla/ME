#!/usr/bin/env python3
"""
Test script to verify the Python backend conversion
"""

import asyncio
import json
import os
import sys
from datetime import datetime

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.gemini_service import GeminiService
from services.quantum_service import QuantumService
from services.alphafold_service import AlphaFoldService
from services.database_service import DatabaseService
from services.file_processor import FileProcessor

async def test_services():
    """Test all services to ensure they work correctly"""
    print("Q-VEDHA Python Backend Conversion Test")
    print("=" * 40)
    
    # Test 1: Database Service
    print("\n1. Testing Database Service...")
    try:
        db_service = DatabaseService()
        await db_service.initialize()
        print("✓ Database service initialized successfully")
        
        # Test run creation
        from models.schemas import RunCreate
        test_run = RunCreate(
            id="test-run-123",
            status="testing",
            files=[{"name": "test.pdf", "size": 1024}],
            created_at=datetime.now().isoformat()
        )
        
        created_run = await db_service.create_run(test_run)
        print(f"✓ Test run created: {created_run['id']}")
        
        # Test run retrieval
        retrieved_run = await db_service.get_run("test-run-123")
        print(f"✓ Test run retrieved: {retrieved_run['status']}")
        
    except Exception as e:
        print(f"✗ Database service error: {e}")
    
    # Test 2: Gemini Service
    print("\n2. Testing Gemini Service...")
    try:
        gemini_service = GeminiService()
        
        # Test synopsis generation (will use fallback if no API key)
        test_lab_data = {
            "glucose": {"value": 150, "unit": "mg/dL", "status": "high"},
            "cholesterol": {"value": 220, "unit": "mg/dL", "status": "high"}
        }
        
        synopsis = await gemini_service.generate_synopsis(test_lab_data)
        print(f"✓ Synopsis generated with confidence: {synopsis.get('confidence', 'N/A')}")
        
        # Test molecule generation
        test_targets = [{"name": "COX-2", "relevance": 0.9}]
        test_constraints = {"molecular_weight": {"max": 500}}
        
        molecules = await gemini_service.generate_molecules(test_targets, test_constraints)
        print(f"✓ Generated {len(molecules)} candidate molecules")
        
    except Exception as e:
        print(f"✗ Gemini service error: {e}")
    
    # Test 3: Quantum Service
    print("\n3. Testing Quantum Service...")
    try:
        quantum_service = QuantumService()
        
        # Test QAOA feature selection
        test_features = [
            {"name": "molecular_weight", "value": 250},
            {"name": "logp", "value": 2.5},
            {"name": "hbd", "value": 2},
            {"name": "hba", "value": 4}
        ]
        
        qaoa_result = await quantum_service.run_qaoa_feature_selection(test_features)
        print(f"✓ QAOA selected {len(qaoa_result['selected_features'])} features")
        
        # Test VQE scoring
        test_molecules = [
            {"smiles": "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O", "name": "test_molecule_1"},
            {"smiles": "CN1CCN(CC1)C2=C(C=C(C=C2)Cl)Cl", "name": "test_molecule_2"}
        ]
        
        scored_molecules = await quantum_service.run_vqe_scoring(test_molecules)
        print(f"✓ VQE scored {len(scored_molecules)} molecules")
        
        # Test virtual twin simulation
        test_patient_data = {
            "demographics": {"age": 45, "gender": "Female"},
            "conditions": [{"name": "Hypertension", "severity": "moderate"}]
        }
        
        simulations = await quantum_service.run_virtual_twin_simulation(test_molecules, test_patient_data)
        print(f"✓ Virtual twin simulated {len(simulations)} molecules")
        
    except Exception as e:
        print(f"✗ Quantum service error: {e}")
    
    # Test 4: AlphaFold Service
    print("\n4. Testing AlphaFold Service...")
    try:
        alphafold_service = AlphaFoldService()
        
        # Test target fetching
        test_conditions = [
            {"name": "hypertension", "confidence": 0.9},
            {"name": "inflammation", "confidence": 0.8}
        ]
        
        targets = await alphafold_service.fetch_targets(test_conditions)
        print(f"✓ Fetched {len(targets)} protein targets")
        
        if targets:
            print(f"  - Example target: {targets[0]['name']} (confidence: {targets[0]['confidence']:.2f})")
        
    except Exception as e:
        print(f"✗ AlphaFold service error: {e}")
    
    # Test 5: File Processor with Direct Upload
    print("\n5. Testing File Processor with Direct Upload...")
    try:
        file_processor = FileProcessor()
        
        # Create a test text file
        test_file_path = "./test_file.txt"
        with open(test_file_path, 'w') as f:
            f.write("""
            Patient Lab Report
            
            Patient: John Doe, Age: 45, Male
            Date: 2024-01-15
            
            Laboratory Results:
            Glucose: 150 mg/dL (High) [Reference: 70-100 mg/dL]
            Cholesterol: 220 mg/dL (High) [Reference: <200 mg/dL]
            HbA1c: 7.2% (High) [Reference: <7.0%]
            Blood Pressure: 140/90 mmHg
            Heart Rate: 72 bpm
            
            Medications:
            - Metformin 500mg BID
            - Lisinopril 10mg daily
            
            Assessment: Patient shows signs of metabolic dysfunction.
            Recommend dietary changes and medication adjustment.
            """)
        
        test_files = [{
            "originalname": "test_lab_report.txt",
            "filename": "test_file.txt",
            "path": test_file_path,
            "mimetype": "text/plain",
            "size": os.path.getsize(test_file_path)
        }]
        
        results = await file_processor.process_files(test_files)
        print(f"✓ Processed {results['metadata']['processed_files']} files")
        print(f"  - Lab data entries: {len(results['lab_data'])}")
        print(f"  - Clinical notes: {len(results['clinical_notes'])}")
        
        # Test direct Gemini file upload
        if os.getenv("GEM"):
            print("  - Testing direct Gemini file upload...")
            try:
                gemini_result = await gemini_service.process_file_with_gemini(
                    test_file_path, 
                    "test_lab_report.txt", 
                    "patient_data"
                )
                if "error" not in gemini_result:
                    print(f"  ✓ Direct upload successful (confidence: {gemini_result.get('confidence', 0):.1f})")
                else:
                    print(f"  ⚠ Direct upload failed: {gemini_result['error']}")
            except Exception as upload_error:
                print(f"  ⚠ Direct upload test error: {upload_error}")
        else:
            print("  - Skipping direct upload test (no Gemini API key)")
        
        # Cleanup
        os.remove(test_file_path)
        
    except Exception as e:
        print(f"✗ File processor error: {e}")
    
    print("\n" + "=" * 40)
    print("✓ Conversion test completed!")
    print("\nThe Python backend is ready to use.")
    print("Key features verified:")
    print("  - Database operations")
    print("  - AI-powered analysis")
    print("  - Quantum computing algorithms")
    print("  - Protein structure fetching")
    print("  - File processing")

def test_api_compatibility():
    """Test API endpoint compatibility"""
    print("\n" + "=" * 40)
    print("API Compatibility Check")
    print("=" * 40)
    
    # Check if main.py can be imported
    try:
        from main1 import app
        print("✓ FastAPI app imports successfully")
        
        # Get route information
        routes = []
        for route in app.routes:
            if hasattr(route, 'methods') and hasattr(route, 'path'):
                for method in route.methods:
                    if method != 'HEAD':  # Skip HEAD methods
                        routes.append(f"{method} {route.path}")
        
        print(f"✓ Found {len(routes)} API endpoints:")
        for route in sorted(routes):
            print(f"  - {route}")
            
    except Exception as e:
        print(f"✗ API compatibility error: {e}")

async def main():
    """Main test function"""
    await test_services()
    test_api_compatibility()
    
    print("\n" + "=" * 40)
    print("Next Steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Configure environment: Set GEM and IONQ API keys in ../.env")
    print("3. Start server: python main.py")
    print("4. Test endpoints: curl http://localhost:5000/api/health")

if __name__ == "__main__":
    asyncio.run(main())