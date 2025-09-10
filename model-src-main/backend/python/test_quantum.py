#!/usr/bin/env python3
"""
Test script for Q-VEDHA quantum service
"""

import json
import sys
from quantum_service import QuantumDrugDiscovery

def test_feature_selection():
    """Test QAOA feature selection"""
    print("🧪 Testing QAOA Feature Selection...")
    
    quantum_service = QuantumDrugDiscovery()
    
    # Mock features
    features = [
        {"name": "Hemoglobin", "value": 12.5, "unit": "g/dL"},
        {"name": "White Blood Cells", "value": 8500, "unit": "/μL"},
        {"name": "Glucose", "value": 95, "unit": "mg/dL"},
        {"name": "Creatinine", "value": 1.1, "unit": "mg/dL"},
        {"name": "ALT", "value": 25, "unit": "U/L"}
    ]
    
    try:
        result = quantum_service.qaoa_feature_selection(features)
        print(f"✅ QAOA-FS completed: {len(result['selected_features'])} features selected")
        print(f"   Energy: {result['qaoa_energy']:.4f}")
        return True
    except Exception as e:
        print(f"❌ QAOA-FS failed: {e}")
        return False

def test_vqe_scoring():
    """Test VQE molecular scoring"""
    print("🧪 Testing VQE Molecular Scoring...")
    
    quantum_service = QuantumDrugDiscovery()
    
    # Mock molecules
    molecules = [
        {
            "smiles": "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
            "name": "Test Molecule 1",
            "properties": {"mw": 206.28, "logp": 3.97}
        },
        {
            "smiles": "CN1CCN(CC1)C2=C(C=C(C=C2)Cl)Cl",
            "name": "Test Molecule 2", 
            "properties": {"mw": 245.15, "logp": 2.45}
        }
    ]
    
    try:
        result = quantum_service.vqe_molecular_scoring(molecules)
        print(f"✅ VQE scoring completed: {len(result)} molecules scored")
        for mol in result:
            print(f"   {mol['name']}: Energy={mol['vqe_energy']:.4f}, Score={mol['score']:.3f}")
        return True
    except Exception as e:
        print(f"❌ VQE scoring failed: {e}")
        return False

def test_quantum_kernels():
    """Test quantum kernel computation"""
    print("🧪 Testing Quantum Kernels...")
    
    quantum_service = QuantumDrugDiscovery()
    
    # Mock data blocks
    import numpy as np
    blocks = [np.random.rand(4) for _ in range(3)]
    prototypes = [np.random.rand(4) for _ in range(2)]
    
    try:
        result = quantum_service.quantum_kernel_similarity(blocks, prototypes)
        print(f"✅ Quantum kernels completed: {len(result['kernel_matrix'])}x{len(result['kernel_matrix'][0])} matrix")
        print(f"   Algorithm: {result['algorithm']}")
        return True
    except Exception as e:
        print(f"❌ Quantum kernels failed: {e}")
        return False

def test_grover_search():
    """Test Grover molecular search"""
    print("🧪 Testing Grover Search...")
    
    quantum_service = QuantumDrugDiscovery()
    
    # Mock scored molecules
    molecules = [
        {"smiles": "mol1", "score": 0.9},
        {"smiles": "mol2", "score": 0.6},
        {"smiles": "mol3", "score": 0.85},
        {"smiles": "mol4", "score": 0.3}
    ]
    
    try:
        result = quantum_service.grover_molecular_search(molecules, threshold=0.8)
        print(f"✅ Grover search completed: {result['marked_count']} molecules above threshold")
        print(f"   Success probability: {result['success_probability']:.3f}")
        return True
    except Exception as e:
        print(f"❌ Grover search failed: {e}")
        return False

def main():
    """Run all quantum service tests"""
    print("🚀 Q-VEDHA Quantum Service Test Suite")
    print("=" * 50)
    
    tests = [
        test_feature_selection,
        test_vqe_scoring,
        test_quantum_kernels,
        test_grover_search
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All quantum services are working correctly!")
        return 0
    else:
        print("⚠️  Some quantum services need attention")
        return 1

if __name__ == "__main__":
    sys.exit(main())