#!/usr/bin/env python3
"""
Example script demonstrating Gemini direct file upload functionality
"""

import asyncio
import os
import sys
from datetime import datetime

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.gemini_service import GeminiService

async def demo_direct_upload():
    """Demonstrate direct file upload to Gemini"""
    print("Gemini Direct File Upload Demo")
    print("=" * 35)
    
    # Initialize Gemini service
    gemini_service = GeminiService()
    
    if not gemini_service.api_key:
        print("❌ Gemini API key not found!")
        print("Please set the GEM environment variable in your .env file")
        return
    
    print("✅ Gemini API key found")
    
    # Create a sample medical file
    sample_file = "./sample_medical_report.txt"
    
    print(f"\n📄 Creating sample medical file: {sample_file}")
    with open(sample_file, 'w') as f:
        f.write("""
MEDICAL LABORATORY REPORT

Patient Information:
Name: Jane Smith
Age: 52
Gender: Female
DOB: 1971-08-15
MRN: 12345678

Test Date: 2024-01-20
Ordering Physician: Dr. Johnson

LABORATORY RESULTS:

CHEMISTRY PANEL:
Glucose (Fasting): 145 mg/dL [HIGH] (Reference: 70-100 mg/dL)
Hemoglobin A1c: 7.8% [HIGH] (Reference: <7.0%)
Total Cholesterol: 245 mg/dL [HIGH] (Reference: <200 mg/dL)
LDL Cholesterol: 165 mg/dL [HIGH] (Reference: <100 mg/dL)
HDL Cholesterol: 38 mg/dL [LOW] (Reference: >40 mg/dL)
Triglycerides: 210 mg/dL [HIGH] (Reference: <150 mg/dL)
Creatinine: 1.2 mg/dL [NORMAL] (Reference: 0.6-1.2 mg/dL)
BUN: 18 mg/dL [NORMAL] (Reference: 7-20 mg/dL)

COMPLETE BLOOD COUNT:
White Blood Cells: 7.2 K/uL [NORMAL] (Reference: 4.0-11.0 K/uL)
Red Blood Cells: 4.1 M/uL [NORMAL] (Reference: 3.8-5.2 M/uL)
Hemoglobin: 12.8 g/dL [NORMAL] (Reference: 12.0-16.0 g/dL)
Hematocrit: 38.5% [NORMAL] (Reference: 36-46%)
Platelets: 285 K/uL [NORMAL] (Reference: 150-450 K/uL)

VITAL SIGNS:
Blood Pressure: 148/92 mmHg [HIGH]
Heart Rate: 78 bpm [NORMAL]
Temperature: 98.6°F [NORMAL]
Weight: 165 lbs
Height: 5'4"
BMI: 28.3 [OVERWEIGHT]

CURRENT MEDICATIONS:
- Metformin 1000mg twice daily
- Atorvastatin 20mg once daily
- Lisinopril 10mg once daily

ALLERGIES:
- Penicillin (rash)
- Shellfish (hives)

CLINICAL IMPRESSION:
1. Type 2 Diabetes Mellitus - poorly controlled
2. Dyslipidemia
3. Hypertension
4. Overweight

RECOMMENDATIONS:
1. Increase Metformin to 1000mg three times daily
2. Add Glipizide 5mg twice daily
3. Increase Lisinopril to 20mg daily
4. Dietary consultation for weight management
5. Follow-up in 3 months

Dr. Sarah Johnson, MD
Internal Medicine
License: MD123456
""")
    
    print("✅ Sample file created")
    
    # Test different analysis types
    analysis_types = [
        ("patient_data", "Patient Data Extraction"),
        ("lab_values", "Lab Values Extraction"),
        ("comprehensive", "Comprehensive Analysis")
    ]
    
    for analysis_type, description in analysis_types:
        print(f"\n🔬 Testing {description}...")
        try:
            result = await gemini_service.process_file_with_gemini(
                sample_file, 
                "sample_medical_report.txt", 
                analysis_type
            )
            
            if "error" in result:
                print(f"❌ Error: {result['error']}")
            else:
                print(f"✅ Success! Confidence: {result.get('confidence', 0):.1f}")
                print(f"📊 Analysis preview:")
                analysis_preview = result.get('analysis', '')[:200]
                print(f"   {analysis_preview}...")
                
        except Exception as e:
            print(f"❌ Error during {description}: {e}")
    
    # Test specific extraction methods
    print(f"\n🧬 Testing Patient Data Extraction...")
    try:
        patient_data = await gemini_service.extract_patient_data_from_file(
            sample_file, 
            "sample_medical_report.txt"
        )
        
        print(f"✅ Patient data extracted!")
        print(f"   Demographics: Age {patient_data.get('demographics', {}).get('age', 'N/A')}, "
              f"Gender {patient_data.get('demographics', {}).get('gender', 'N/A')}")
        print(f"   Conditions: {len(patient_data.get('conditions', []))} found")
        print(f"   Medications: {len(patient_data.get('medications', []))} found")
        print(f"   Lab values: {len(patient_data.get('labs', []))} found")
        print(f"   Confidence: {patient_data.get('metadata', {}).get('confidence', 0):.2f}")
        
    except Exception as e:
        print(f"❌ Patient data extraction error: {e}")
    
    print(f"\n🔬 Testing Lab Values Extraction...")
    try:
        lab_data = await gemini_service.extract_lab_values_from_file(
            sample_file, 
            "sample_medical_report.txt"
        )
        
        print(f"✅ Lab values extracted!")
        print(f"   Lab tests found: {len(lab_data.get('labs', []))}")
        print(f"   Confidence: {lab_data.get('confidence', 0):.2f}")
        
        # Show first few lab values
        labs = lab_data.get('labs', [])
        for i, lab in enumerate(labs[:3]):
            print(f"   - {lab.get('name', 'Unknown')}: {lab.get('value', 'N/A')} {lab.get('unit', '')}")
        
        if len(labs) > 3:
            print(f"   ... and {len(labs) - 3} more")
            
    except Exception as e:
        print(f"❌ Lab values extraction error: {e}")
    
    # Cleanup
    print(f"\n🧹 Cleaning up...")
    if os.path.exists(sample_file):
        os.remove(sample_file)
        print(f"✅ Sample file removed")
    
    print(f"\n🎉 Demo completed!")
    print(f"\nKey Benefits of Direct File Upload:")
    print(f"  ✓ No need to extract text manually")
    print(f"  ✓ Better accuracy with native file parsing")
    print(f"  ✓ Supports multiple file formats (PDF, DOCX, images, etc.)")
    print(f"  ✓ Preserves document structure and formatting")
    print(f"  ✓ Handles complex layouts and tables")

def main():
    """Main function"""
    try:
        asyncio.run(demo_direct_upload())
    except KeyboardInterrupt:
        print("\n\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")

if __name__ == "__main__":
    main()