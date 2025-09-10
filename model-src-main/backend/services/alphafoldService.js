const axios = require('axios');
const fs = require('fs');
const path = require('path');

class AlphaFoldService {
  constructor() {
    this.baseUrl = 'https://alphafold.ebi.ac.uk/api';
    this.cacheDir = path.join(__dirname, '../cache/alphafold');
    this.ensureCacheDir();
  }

  ensureCacheDir() {
    if (!fs.existsSync(this.cacheDir)) {
      fs.mkdirSync(this.cacheDir, { recursive: true });
    }
  }

  async fetchTargets(conditions) {
    try {
      console.log('Fetching AlphaFold targets for conditions:', conditions);
      
      const targets = [];
      
      for (const condition of conditions) {
        const conditionTargets = await this.getTargetsForCondition(condition);
        targets.push(...conditionTargets);
      }
      
      // Remove duplicates and sort by confidence
      const uniqueTargets = this.deduplicateTargets(targets);
      
      return uniqueTargets.slice(0, 10); // Limit to top 10 targets
    } catch (error) {
      console.error('AlphaFold fetch error:', error);
      throw new Error(`Target fetching failed: ${error.message}`);
    }
  }

  async getTargetsForCondition(condition) {
    try {
      // Map condition to known protein targets
      const targetMapping = this.getConditionTargetMapping();
      const potentialTargets = targetMapping[condition.name] || targetMapping['default'];
      
      const targets = [];
      
      for (const targetInfo of potentialTargets) {
        const structure = await this.fetchProteinStructure(targetInfo.uniprot_id);
        if (structure) {
          targets.push({
            ...targetInfo,
            condition: condition.name,
            confidence: condition.confidence * targetInfo.relevance,
            structure: structure,
            binding_sites: await this.predictBindingSites(structure)
          });
        }
      }
      
      return targets;
    } catch (error) {
      console.error('Condition target mapping error:', error);
      return [];
    }
  }

  async fetchProteinStructure(uniprotId) {
    try {
      // Check cache first
      const cacheFile = path.join(this.cacheDir, `${uniprotId}.json`);
      if (fs.existsSync(cacheFile)) {
        const cached = JSON.parse(fs.readFileSync(cacheFile, 'utf8'));
        if (Date.now() - cached.timestamp < 24 * 60 * 60 * 1000) { // 24 hour cache
          return cached.data;
        }
      }

      // Fetch from AlphaFold API
      const response = await axios.get(`${this.baseUrl}/prediction/${uniprotId}`, {
        timeout: 10000
      });
      
      if (response.data && response.data.length > 0) {
        const structure = {
          uniprot_id: uniprotId,
          gene_name: response.data[0].gene,
          organism: response.data[0].organism_scientific_name,
          pdb_url: response.data[0].pdbUrl,
          cif_url: response.data[0].cifUrl,
          confidence: this.parseConfidenceScores(response.data[0]),
          length: response.data[0].uniprotEnd - response.data[0].uniprotStart + 1,
          fetched_at: new Date().toISOString()
        };

        // Cache the result
        fs.writeFileSync(cacheFile, JSON.stringify({
          data: structure,
          timestamp: Date.now()
        }));

        return structure;
      }
      
      return null;
    } catch (error) {
      console.error(`AlphaFold API error for ${uniprotId}:`, error.message);
      
      // Return mock structure for development
      return this.getMockStructure(uniprotId);
    }
  }

  parseConfidenceScores(data) {
    // AlphaFold confidence categories
    return {
      very_high: 0.9, // pLDDT > 90
      confident: 0.8, // pLDDT 70-90
      low: 0.6,      // pLDDT 50-70
      very_low: 0.3  // pLDDT < 50
    };
  }

  async predictBindingSites(structure) {
    try {
      // Simulate binding site prediction
      // In production, this would use actual pocket detection algorithms
      const numSites = Math.floor(Math.random() * 3) + 1; // 1-3 sites
      const sites = [];
      
      for (let i = 0; i < numSites; i++) {
        sites.push({
          site_id: `site_${i + 1}`,
          center: {
            x: Math.random() * 100 - 50,
            y: Math.random() * 100 - 50,
            z: Math.random() * 100 - 50
          },
          volume: Math.random() * 1000 + 200, // Å³
          druggability_score: Math.random() * 0.8 + 0.2,
          residues: this.generateBindingSiteResidues(),
          pocket_type: ['orthosteric', 'allosteric', 'cryptic'][Math.floor(Math.random() * 3)]
        });
      }
      
      return sites;
    } catch (error) {
      console.error('Binding site prediction error:', error);
      return [];
    }
  }

  generateBindingSiteResidues() {
    const residues = ['ALA', 'ARG', 'ASN', 'ASP', 'CYS', 'GLU', 'GLN', 'GLY', 
                     'HIS', 'ILE', 'LEU', 'LYS', 'MET', 'PHE', 'PRO', 'SER', 
                     'THR', 'TRP', 'TYR', 'VAL'];
    
    const numResidues = Math.floor(Math.random() * 10) + 5; // 5-15 residues
    const siteResidues = [];
    
    for (let i = 0; i < numResidues; i++) {
      siteResidues.push({
        residue: residues[Math.floor(Math.random() * residues.length)],
        position: Math.floor(Math.random() * 500) + 1,
        interaction_type: ['hydrophobic', 'hydrogen_bond', 'electrostatic', 'van_der_waals'][Math.floor(Math.random() * 4)]
      });
    }
    
    return siteResidues;
  }

  getConditionTargetMapping() {
    return {
      'infection': [
        { uniprot_id: 'P0A7B8', name: 'DNA Gyrase', relevance: 0.9, pathway: 'DNA replication' },
        { uniprot_id: 'P0A9P0', name: 'RNA Polymerase', relevance: 0.8, pathway: 'Transcription' },
        { uniprot_id: 'P60438', name: 'Ribosomal Protein', relevance: 0.7, pathway: 'Translation' }
      ],
      'inflammation': [
        { uniprot_id: 'P35354', name: 'COX-2', relevance: 0.9, pathway: 'Prostaglandin synthesis' },
        { uniprot_id: 'P01375', name: 'TNF-alpha', relevance: 0.8, pathway: 'Inflammatory response' },
        { uniprot_id: 'P05231', name: 'IL-6', relevance: 0.7, pathway: 'Cytokine signaling' }
      ],
      'metabolic_disorder': [
        { uniprot_id: 'P06213', name: 'Insulin Receptor', relevance: 0.9, pathway: 'Glucose metabolism' },
        { uniprot_id: 'P04406', name: 'GAPDH', relevance: 0.7, pathway: 'Glycolysis' },
        { uniprot_id: 'P11498', name: 'Pyruvate Carboxylase', relevance: 0.6, pathway: 'Gluconeogenesis' }
      ],
      'cardiovascular': [
        { uniprot_id: 'P08183', name: 'ACE', relevance: 0.9, pathway: 'Blood pressure regulation' },
        { uniprot_id: 'P05067', name: 'Amyloid Precursor', relevance: 0.6, pathway: 'Vascular health' }
      ],
      'default': [
        { uniprot_id: 'P04637', name: 'p53', relevance: 0.8, pathway: 'Cell cycle regulation' },
        { uniprot_id: 'P42574', name: 'Caspase-3', relevance: 0.7, pathway: 'Apoptosis' },
        { uniprot_id: 'P31749', name: 'AKT1', relevance: 0.8, pathway: 'Cell survival' }
      ]
    };
  }

  getMockStructure(uniprotId) {
    return {
      uniprot_id: uniprotId,
      gene_name: `GENE_${uniprotId.slice(-4)}`,
      organism: 'Homo sapiens',
      pdb_url: `https://alphafold.ebi.ac.uk/files/AF-${uniprotId}-F1-model_v4.pdb`,
      cif_url: `https://alphafold.ebi.ac.uk/files/AF-${uniprotId}-F1-model_v4.cif`,
      confidence: {
        very_high: 0.85,
        confident: 0.75,
        low: 0.55,
        very_low: 0.25
      },
      length: Math.floor(Math.random() * 800) + 200,
      fetched_at: new Date().toISOString(),
      mock: true
    };
  }

  deduplicateTargets(targets) {
    const seen = new Set();
    const unique = [];
    
    for (const target of targets) {
      if (!seen.has(target.uniprot_id)) {
        seen.add(target.uniprot_id);
        unique.push(target);
      }
    }
    
    return unique.sort((a, b) => b.confidence - a.confidence);
  }
}

module.exports = new AlphaFoldService();