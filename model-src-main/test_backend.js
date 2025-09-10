// Quick test script to verify backend functionality
const axios = require('axios');

const BASE_URL = 'http://localhost:5000';

async function testBackend() {
  try {
    console.log('🧪 Testing Q-VEDHA Backend...\n');

    // Test 1: Health check
    console.log('1. Testing health endpoint...');
    const healthResponse = await axios.get(`${BASE_URL}/api/health`);
    console.log('✅ Health check:', healthResponse.data);
    console.log('');

    // Test 2: Patient data extraction
    console.log('2. Testing patient data extraction...');
    const extractResponse = await axios.post(`${BASE_URL}/api/extract-patient-data`, {
      runId: 'test-run-123',
      files: [
        { name: 'test-lab-report.pdf', size: 1024 },
        { name: 'patient-history.txt', size: 512 }
      ]
    });
    console.log('✅ Patient data extraction successful');
    console.log('Patient Demographics:', extractResponse.data.patientData.demographics);
    console.log('Conditions found:', extractResponse.data.patientData.conditions.length);
    console.log('Labs found:', extractResponse.data.patientData.labs.length);
    console.log('Virtual Twin Analysis confidence:', extractResponse.data.virtualTwinAnalysis.confidence);
    console.log('');

    console.log('🎉 All backend tests passed!');
    console.log('Backend is working properly with gemini-1.5-flash');

  } catch (error) {
    console.error('❌ Backend test failed:', error.response?.data || error.message);
  }
}

// Run the test
testBackend();