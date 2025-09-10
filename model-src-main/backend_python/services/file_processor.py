import os
import json
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime
import PyPDF2
from docx import Document
from PIL import Image
import asyncio
import rich
import rich.markdown as md

# Import your service files (assuming they are in a 'services' directory)
from .gemini_service import GeminiService

class FileProcessor:
    def __init__(self):
        self.supported_types = {
            'application/pdf': self._process_pdf,
            'application/msword': self._process_doc,
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': self._process_docx,
            'text/plain': self._process_text,
            'text/csv': self._process_csv,
            'application/json': self._process_json,
            'image/jpeg': self._process_image,
            'image/png': self._process_image
        }
        self.gemini_service = GeminiService()

    async def process_files(self, files: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Process uploaded files and extract data"""
        results = {
            "lab_data": [],
            "clinical_notes": [],
            "images": [],
            "metadata": {
                "total_files": len(files),
                "processed_files": 0,
                "failed_files": 0,
                "processing_errors": []
            }
        }

        for file_info in files:
            try:
                rich.print(f"[bold blue]Processing file:[/bold blue] {file_info['originalname']}")
                
                # Check for supported file types and process
                if file_info['mimetype'] in self.supported_types:
                    # Use direct Gemini file upload when possible
                    if self.gemini_service._is_file_supported_for_upload(file_info['originalname']):
                        patient_data = await self.gemini_service.extract_patient_data_from_file(
                            file_info['path'], 
                            file_info['originalname']
                        )
                        await self._classify_and_store(patient_data, file_info, results)
                    else:
                        # Fallback to text-based extraction for unsupported types
                        extracted_data = await self.supported_types[file_info['mimetype']](file_info)
                        if "text" in extracted_data:
                            patient_data = await self.gemini_service.extract_patient_data_from_text(
                                extracted_data["text"], 
                                file_info['originalname']
                            )
                            await self._classify_and_store(patient_data, file_info, results)
                        else:
                            # Handle non-text files like CSV and JSON
                            await self._classify_and_store(extracted_data, file_info, results)
                            
                else:
                    raise Exception(f"Unsupported file type: {file_info['mimetype']}")
                
                results["metadata"]["processed_files"] += 1
            except Exception as error:
                rich.print(f"[bold red]Error processing file {file_info['originalname']}:[/bold red] {error}")
                results["metadata"]["failed_files"] += 1
                results["metadata"]["processing_errors"].append({
                    "filename": file_info['originalname'],
                    "error": str(error)
                })

        return results

    async def _process_pdf(self, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """Process PDF file"""
        try:
            with open(file_info['path'], 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                return {
                    "type": "pdf",
                    "filename": file_info['originalname'],
                    "text": text,
                    "pages": len(pdf_reader.pages),
                    "metadata": {}
                }
        except Exception as error:
            raise Exception(f"PDF processing failed: {str(error)}")

    async def _process_doc(self, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """Process DOC file (basic support)"""
        raise Exception("DOC files not fully supported. Please convert to DOCX format.")

    async def _process_docx(self, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """Process DOCX file"""
        try:
            doc = Document(file_info['path'])
            text = ""
            
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            return {
                "type": "docx",
                "filename": file_info['originalname'],
                "text": text,
                "paragraphs": len(doc.paragraphs)
            }
        except Exception as error:
            raise Exception(f"DOCX processing failed: {str(error)}")

    async def _process_text(self, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """Process text file"""
        try:
            with open(file_info['path'], 'r', encoding='utf-8') as file:
                text = file.read()
            
            return {
                "type": "text",
                "filename": file_info['originalname'],
                "text": text
            }
        except Exception as error:
            raise Exception(f"Text processing failed: {str(error)}")

    async def _process_csv(self, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """Process CSV file"""
        try:
            df = pd.read_csv(file_info['path'])
            
            return {
                "type": "csv",
                "filename": file_info['originalname'],
                "headers": df.columns.tolist(),
                "data": df.to_dict('records'),
                "rows": len(df)
            }
        except Exception as error:
            raise Exception(f"CSV processing failed: {str(error)}")

    async def _process_json(self, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """Process JSON file"""
        try:
            with open(file_info['path'], 'r', encoding='utf-8') as file:
                data = json.load(file)
            
            return {
                "type": "json",
                "filename": file_info['originalname'],
                "data": data
            }
        except Exception as error:
            raise Exception(f"JSON processing failed: {str(error)}")

    async def _process_image(self, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """Process image file"""
        try:
            file_stats = os.stat(file_info['path'])
            
            try:
                with Image.open(file_info['path']) as img:
                    width, height = img.size
                    format_info = img.format
            except Exception:
                width, height, format_info = None, None, None
            
            return {
                "type": "image",
                "filename": file_info['originalname'],
                "path": file_info['path'],
                "size": file_stats.st_size,
                "mimetype": file_info['mimetype'],
                "dimensions": {"width": width, "height": height} if width and height else None,
                "format": format_info,
                "text": None
            }
        except Exception as error:
            raise Exception(f"Image processing failed: {str(error)}")

    async def _classify_and_store(self, extracted_data: Dict[str, Any], file_info: Dict[str, Any], results: Dict[str, Any]):
        """Classify extracted data and store appropriately using the correct GeminiService methods."""
        try:
            if extracted_data and extracted_data.get('labs') and len(extracted_data['labs']) > 0:
                results["lab_data"].append({
                    "source_file": file_info['originalname'],
                    "extraction_method": "gemini_api" if extracted_data.get("metadata", {}).get("confidence", 0.0) > 0.1 else "local_parser",
                    **extracted_data
                })
            
            if extracted_data and extracted_data.get('demographics'):
                results["clinical_notes"].append({
                    "source_file": file_info['originalname'],
                    "content": "Processed via API for patient data.",
                    "type": "clinical_note",
                    "patient_data": extracted_data,
                    "extracted_at": datetime.now().isoformat()
                })
            elif extracted_data.get("type") == "image":
                results["images"].append(extracted_data)
            else:
                # Store non-lab or non-patient data as a generic clinical note
                if self._contains_medical_content(extracted_data.get("text", "")):
                    results["clinical_notes"].append({
                        "source_file": file_info['originalname'],
                        "content": extracted_data.get("text", "Content not extracted."),
                        "type": extracted_data.get("type", "unknown"),
                        "extracted_at": datetime.now().isoformat()
                    })

        except Exception as error:
            rich.print(f"[bold red]Classification error:[/bold red] {error}")
            results["metadata"]["processing_errors"].append({
                "filename": file_info['originalname'],
                "error": f"Classification failed: {str(error)}"
            })

    def _contains_medical_content(self, text: str) -> bool:
        """Check if text contains medical content"""
        medical_keywords = [
            'patient', 'diagnosis', 'treatment', 'medication', 'symptoms',
            'blood', 'urine', 'glucose', 'cholesterol', 'hemoglobin',
            'white blood cell', 'red blood cell', 'platelet', 'creatinine',
            'bilirubin', 'albumin', 'protein', 'enzyme', 'hormone',
            'mg/dl', 'mmol/l', 'g/dl', 'iu/l', 'ng/ml', 'pg/ml',
            'normal', 'abnormal', 'elevated', 'decreased', 'reference range'
        ]
        
        lower_text = text.lower()
        return any(keyword in lower_text for keyword in medical_keywords)

    def _extract_labs_from_csv(self, csv_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract lab values from CSV data"""
        labs = []
        
        try:
            possible_test_columns = ['test', 'test_name', 'parameter', 'analyte']
            possible_value_columns = ['value', 'result', 'measurement']
            possible_unit_columns = ['unit', 'units', 'uom']
            possible_range_columns = ['reference', 'ref_range', 'normal_range']
            
            headers = [h.lower() for h in csv_data["headers"]]
            
            test_col = next((col for col in possible_test_columns if col in headers), None)
            value_col = next((col for col in possible_value_columns if col in headers), None)
            unit_col = next((col for col in possible_unit_columns if col in headers), None)
            range_col = next((col for col in possible_range_columns if col in headers), None)
            
            if test_col and value_col:
                for row in csv_data["data"]:
                    test_name = row.get(test_col)
                    try:
                        value = float(row.get(value_col, 0))
                    except (ValueError, TypeError):
                        continue
                    
                    if test_name and not pd.isna(value):
                        labs.append({
                            "name": test_name,
                            "value": value,
                            "unit": row.get(unit_col, "") if unit_col else "",
                            "ref_range": row.get(range_col, "") if range_col else "",
                            "confidence": 0.9
                        })
        
        except Exception as error:
            rich.print(f"[bold red]CSV lab extraction error:[/bold red] {error}")
        
        return labs

    async def cleanup_files(self, files: List[Dict[str, Any]]):
        """Cleanup uploaded files after processing"""
        for file_info in files:
            try:
                if os.path.exists(file_info['path']):
                    os.unlink(file_info['path'])
            except Exception as error:
                rich.print(f"[bold red]Error cleaning up file {file_info['path']}:[/bold red] {error}")