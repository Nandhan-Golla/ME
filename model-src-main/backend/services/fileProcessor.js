const fs = require('fs');
const path = require('path');
const pdfParse = require('pdf-parse');
const mammoth = require('mammoth');
const csv = require('csv-parser');
const geminiService = require('./geminiService');

class FileProcessor {
  constructor() {
    this.supportedTypes = {
      'application/pdf': this.processPDF,
      'application/msword': this.processDoc,
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': this.processDocx,
      'text/plain': this.processText,
      'text/csv': this.processCSV,
      'application/json': this.processJSON,
      'image/jpeg': this.processImage,
      'image/png': this.processImage
    };
  }

  async processFiles(files) {
    const results = {
      lab_data: [],
      clinical_notes: [],
      images: [],
      metadata: {
        total_files: files.length,
        processed_files: 0,
        failed_files: 0,
        processing_errors: []
      }
    };

    for (const file of files) {
      try {
        console.log(`Processing file: ${file.originalname}`);
        
        const processor = this.supportedTypes[file.mimetype];
        if (!processor) {
          throw new Error(`Unsupported file type: ${file.mimetype}`);
        }

        const extractedData = await processor.call(this, file);
        
        // Classify and store the extracted data
        await this.classifyAndStore(extractedData, file, results);
        
        results.metadata.processed_files++;
      } catch (error) {
        console.error(`Error processing file ${file.originalname}:`, error);
        results.metadata.failed_files++;
        results.metadata.processing_errors.push({
          filename: file.originalname,
          error: error.message
        });
      }
    }

    return results;
  }

  async processPDF(file) {
    const buffer = fs.readFileSync(file.path);
    const data = await pdfParse(buffer);
    
    return {
      type: 'pdf',
      filename: file.originalname,
      text: data.text,
      pages: data.numpages,
      metadata: data.info
    };
  }

  async processDoc(file) {
    const buffer = fs.readFileSync(file.path);
    const result = await mammoth.extractRawText({ buffer });
    
    return {
      type: 'doc',
      filename: file.originalname,
      text: result.value,
      messages: result.messages
    };
  }

  async processDocx(file) {
    const buffer = fs.readFileSync(file.path);
    const result = await mammoth.extractRawText({ buffer });
    
    return {
      type: 'docx',
      filename: file.originalname,
      text: result.value,
      messages: result.messages
    };
  }

  async processText(file) {
    const text = fs.readFileSync(file.path, 'utf8');
    
    return {
      type: 'text',
      filename: file.originalname,
      text: text
    };
  }

  async processCSV(file) {
    return new Promise((resolve, reject) => {
      const results = [];
      const headers = [];
      
      fs.createReadStream(file.path)
        .pipe(csv())
        .on('headers', (headerList) => {
          headers.push(...headerList);
        })
        .on('data', (data) => {
          results.push(data);
        })
        .on('end', () => {
          resolve({
            type: 'csv',
            filename: file.originalname,
            headers: headers,
            data: results,
            rows: results.length
          });
        })
        .on('error', reject);
    });
  }

  async processJSON(file) {
    const text = fs.readFileSync(file.path, 'utf8');
    const data = JSON.parse(text);
    
    return {
      type: 'json',
      filename: file.originalname,
      data: data
    };
  }

  async processImage(file) {
    // For images, we'll store metadata and path for potential OCR processing
    const stats = fs.statSync(file.path);
    
    return {
      type: 'image',
      filename: file.originalname,
      path: file.path,
      size: stats.size,
      mimetype: file.mimetype,
      // Note: OCR processing could be added here using libraries like Tesseract.js
      text: null // Placeholder for OCR text extraction
    };
  }

  async classifyAndStore(extractedData, file, results) {
    try {
      // Use Gemini to classify the content and extract lab values
      if (extractedData.text) {
        const labValues = await geminiService.extractLabValues(
          extractedData.text, 
          file.originalname
        );
        
        if (labValues.labs && labValues.labs.length > 0) {
          results.lab_data.push({
            source_file: file.originalname,
            extraction_method: 'gemini_llm',
            ...labValues
          });
        }
        
        // Store as clinical notes if it contains medical text
        if (this.containsMedicalContent(extractedData.text)) {
          results.clinical_notes.push({
            source_file: file.originalname,
            content: extractedData.text,
            type: extractedData.type,
            extracted_at: new Date().toISOString()
          });
        }
      } else if (extractedData.data && extractedData.type === 'csv') {
        // Process CSV data for lab values
        const csvLabData = this.extractLabsFromCSV(extractedData);
        if (csvLabData.length > 0) {
          results.lab_data.push({
            source_file: file.originalname,
            extraction_method: 'csv_parser',
            labs: csvLabData,
            metadata: {
              source: file.originalname,
              rows: extractedData.rows,
              headers: extractedData.headers
            }
          });
        }
      } else if (extractedData.type === 'image') {
        results.images.push(extractedData);
      }
    } catch (error) {
      console.error('Classification error:', error);
      // Store as unclassified data
      results.clinical_notes.push({
        source_file: file.originalname,
        content: extractedData.text || 'Binary/unprocessed content',
        type: 'unclassified',
        error: error.message,
        extracted_at: new Date().toISOString()
      });
    }
  }

  containsMedicalContent(text) {
    const medicalKeywords = [
      'patient', 'diagnosis', 'treatment', 'medication', 'symptoms',
      'blood', 'urine', 'glucose', 'cholesterol', 'hemoglobin',
      'white blood cell', 'red blood cell', 'platelet', 'creatinine',
      'bilirubin', 'albumin', 'protein', 'enzyme', 'hormone',
      'mg/dl', 'mmol/l', 'g/dl', 'iu/l', 'ng/ml', 'pg/ml',
      'normal', 'abnormal', 'elevated', 'decreased', 'reference range'
    ];
    
    const lowerText = text.toLowerCase();
    return medicalKeywords.some(keyword => lowerText.includes(keyword));
  }

  extractLabsFromCSV(csvData) {
    const labs = [];
    
    try {
      // Common CSV formats for lab data
      const possibleTestColumns = ['test', 'test_name', 'parameter', 'analyte'];
      const possibleValueColumns = ['value', 'result', 'measurement'];
      const possibleUnitColumns = ['unit', 'units', 'uom'];
      const possibleRangeColumns = ['reference', 'ref_range', 'normal_range'];
      
      const headers = csvData.headers.map(h => h.toLowerCase());
      
      const testCol = possibleTestColumns.find(col => headers.includes(col));
      const valueCol = possibleValueColumns.find(col => headers.includes(col));
      const unitCol = possibleUnitColumns.find(col => headers.includes(col));
      const rangeCol = possibleRangeColumns.find(col => headers.includes(col));
      
      if (testCol && valueCol) {
        for (const row of csvData.data) {
          const testName = row[testCol];
          const value = parseFloat(row[valueCol]);
          
          if (testName && !isNaN(value)) {
            labs.push({
              name: testName,
              value: value,
              unit: unitCol ? row[unitCol] : '',
              ref_range: rangeCol ? row[rangeCol] : '',
              confidence: 0.9 // High confidence for structured CSV data
            });
          }
        }
      }
    } catch (error) {
      console.error('CSV lab extraction error:', error);
    }
    
    return labs;
  }

  // Cleanup uploaded files after processing
  async cleanupFiles(files) {
    for (const file of files) {
      try {
        if (fs.existsSync(file.path)) {
          fs.unlinkSync(file.path);
        }
      } catch (error) {
        console.error(`Error cleaning up file ${file.path}:`, error);
      }
    }
  }
}

module.exports = new FileProcessor();