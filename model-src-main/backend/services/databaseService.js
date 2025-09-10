const sqlite3 = require('sqlite3').verbose();
const path = require('path');
const fs = require('fs');

class DatabaseService {
  constructor() {
    this.dbPath = path.join(__dirname, '../data/qvedha.db');
    this.ensureDataDir();
    this.db = null;
  }

  ensureDataDir() {
    const dataDir = path.dirname(this.dbPath);
    if (!fs.existsSync(dataDir)) {
      fs.mkdirSync(dataDir, { recursive: true });
    }
  }

  initialize() {
    return new Promise((resolve, reject) => {
      this.db = new sqlite3.Database(this.dbPath, (err) => {
        if (err) {
          console.error('Database connection error:', err);
          reject(err);
        } else {
          console.log('Connected to SQLite database');
          this.createTables().then(resolve).catch(reject);
        }
      });
    });
  }

  async createTables() {
    const tables = [
      // Runs table - main pipeline executions
      `CREATE TABLE IF NOT EXISTS runs (
        id TEXT PRIMARY KEY,
        status TEXT NOT NULL,
        files TEXT, -- JSON array of file info
        extracted_data TEXT, -- JSON of extracted lab data
        synopsis TEXT, -- JSON of LLM synopsis
        targets TEXT, -- JSON of AlphaFold targets
        selected_features TEXT, -- JSON of quantum-selected features
        candidate_molecules TEXT, -- JSON of generated molecules
        scored_molecules TEXT, -- JSON of VQE-scored molecules
        simulations TEXT, -- JSON of virtual twin results
        best_candidates TEXT, -- JSON of λ ≥ 0.8 candidates
        error TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT
      )`,

      // Molecules table - individual molecule records
      `CREATE TABLE IF NOT EXISTS molecules (
        id TEXT PRIMARY KEY,
        run_id TEXT NOT NULL,
        smiles TEXT NOT NULL,
        name TEXT,
        properties TEXT, -- JSON of molecular properties
        vqe_energy REAL,
        vqe_trace TEXT, -- JSON of VQE optimization trace
        score REAL,
        lambda REAL, -- survival constant
        lambda_uncertainty REAL,
        quantum_metrics TEXT, -- JSON of quantum-derived metrics
        created_at TEXT NOT NULL,
        FOREIGN KEY (run_id) REFERENCES runs (id)
      )`,

      // VQE traces table - detailed quantum optimization data
      `CREATE TABLE IF NOT EXISTS vqe_traces (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        molecule_id TEXT NOT NULL,
        iteration INTEGER NOT NULL,
        energy REAL NOT NULL,
        parameters TEXT, -- JSON array of variational parameters
        gradient_norm REAL,
        timestamp TEXT NOT NULL,
        FOREIGN KEY (molecule_id) REFERENCES molecules (id)
      )`,

      // Chat history table - researcher interactions
      `CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        run_id TEXT,
        message TEXT NOT NULL,
        response TEXT NOT NULL,
        context TEXT, -- JSON of conversation context
        timestamp TEXT NOT NULL,
        FOREIGN KEY (run_id) REFERENCES runs (id)
      )`,

      // Quantum jobs table - track quantum computations
      `CREATE TABLE IF NOT EXISTS quantum_jobs (
        id TEXT PRIMARY KEY,
        run_id TEXT NOT NULL,
        job_type TEXT NOT NULL, -- 'QAOA-FS', 'VQE', 'Grover', etc.
        status TEXT NOT NULL, -- 'pending', 'running', 'completed', 'failed'
        backend TEXT, -- 'Aer', 'IonQ', etc.
        parameters TEXT, -- JSON of job parameters
        result TEXT, -- JSON of job result
        execution_time REAL,
        created_at TEXT NOT NULL,
        completed_at TEXT,
        FOREIGN KEY (run_id) REFERENCES runs (id)
      )`
    ];

    for (const table of tables) {
      await this.runQuery(table);
    }

    console.log('Database tables created/verified');
  }

  runQuery(sql, params = []) {
    return new Promise((resolve, reject) => {
      this.db.run(sql, params, function(err) {
        if (err) {
          reject(err);
        } else {
          resolve({ id: this.lastID, changes: this.changes });
        }
      });
    });
  }

  getQuery(sql, params = []) {
    return new Promise((resolve, reject) => {
      this.db.get(sql, params, (err, row) => {
        if (err) {
          reject(err);
        } else {
          resolve(row);
        }
      });
    });
  }

  allQuery(sql, params = []) {
    return new Promise((resolve, reject) => {
      this.db.all(sql, params, (err, rows) => {
        if (err) {
          reject(err);
        } else {
          resolve(rows);
        }
      });
    });
  }

  async createRun(runData) {
    const sql = `INSERT INTO runs (
      id, status, files, created_at
    ) VALUES (?, ?, ?, ?)`;
    
    const params = [
      runData.id,
      runData.status,
      JSON.stringify(runData.files),
      runData.created_at
    ];

    await this.runQuery(sql, params);
    return this.getRun(runData.id);
  }

  async getRun(runId) {
    const sql = 'SELECT * FROM runs WHERE id = ?';
    const row = await this.getQuery(sql, [runId]);
    
    if (row) {
      return this.parseRunData(row);
    }
    return null;
  }

  async getAllRuns() {
    const sql = 'SELECT * FROM runs ORDER BY created_at DESC';
    const rows = await this.allQuery(sql);
    return rows.map(row => this.parseRunData(row));
  }

  async updateRun(runId, updates) {
    const fields = [];
    const params = [];
    
    for (const [key, value] of Object.entries(updates)) {
      fields.push(`${key} = ?`);
      params.push(typeof value === 'object' ? JSON.stringify(value) : value);
    }
    
    fields.push('updated_at = ?');
    params.push(new Date().toISOString());
    params.push(runId);

    const sql = `UPDATE runs SET ${fields.join(', ')} WHERE id = ?`;
    await this.runQuery(sql, params);
    
    return this.getRun(runId);
  }

  async createMolecule(moleculeData) {
    const sql = `INSERT INTO molecules (
      id, run_id, smiles, name, properties, vqe_energy, vqe_trace, 
      score, lambda, lambda_uncertainty, quantum_metrics, created_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`;
    
    const params = [
      moleculeData.id,
      moleculeData.run_id,
      moleculeData.smiles,
      moleculeData.name,
      JSON.stringify(moleculeData.properties),
      moleculeData.vqe_energy,
      JSON.stringify(moleculeData.vqe_trace),
      moleculeData.score,
      moleculeData.lambda,
      moleculeData.lambda_uncertainty,
      JSON.stringify(moleculeData.quantum_metrics),
      moleculeData.created_at
    ];

    await this.runQuery(sql, params);
    return moleculeData.id;
  }

  async getMoleculesByRun(runId) {
    const sql = 'SELECT * FROM molecules WHERE run_id = ? ORDER BY score DESC';
    const rows = await this.allQuery(sql, [runId]);
    return rows.map(row => this.parseMoleculeData(row));
  }

  async saveVQETrace(moleculeId, trace) {
    const sql = `INSERT INTO vqe_traces (
      molecule_id, iteration, energy, parameters, gradient_norm, timestamp
    ) VALUES (?, ?, ?, ?, ?, ?)`;
    
    for (const point of trace) {
      const params = [
        moleculeId,
        point.iteration,
        point.energy,
        JSON.stringify(point.parameters),
        point.gradient_norm,
        new Date().toISOString()
      ];
      await this.runQuery(sql, params);
    }
  }

  async getVQETrace(moleculeId) {
    const sql = 'SELECT * FROM vqe_traces WHERE molecule_id = ? ORDER BY iteration';
    const rows = await this.allQuery(sql, [moleculeId]);
    return rows.map(row => ({
      iteration: row.iteration,
      energy: row.energy,
      parameters: JSON.parse(row.parameters),
      gradient_norm: row.gradient_norm,
      timestamp: row.timestamp
    }));
  }

  async saveChatMessage(runId, message, response, context) {
    const sql = `INSERT INTO chat_history (
      run_id, message, response, context, timestamp
    ) VALUES (?, ?, ?, ?, ?)`;
    
    const params = [
      runId,
      message,
      response,
      JSON.stringify(context),
      new Date().toISOString()
    ];

    await this.runQuery(sql, params);
  }

  async getChatHistory(runId) {
    const sql = 'SELECT * FROM chat_history WHERE run_id = ? ORDER BY timestamp';
    const rows = await this.allQuery(sql, [runId]);
    return rows.map(row => ({
      id: row.id,
      message: row.message,
      response: row.response,
      context: JSON.parse(row.context || '{}'),
      timestamp: row.timestamp
    }));
  }

  async createQuantumJob(jobData) {
    const sql = `INSERT INTO quantum_jobs (
      id, run_id, job_type, status, backend, parameters, created_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?)`;
    
    const params = [
      jobData.id,
      jobData.run_id,
      jobData.job_type,
      jobData.status,
      jobData.backend,
      JSON.stringify(jobData.parameters),
      jobData.created_at
    ];

    await this.runQuery(sql, params);
  }

  async updateQuantumJob(jobId, updates) {
    const fields = [];
    const params = [];
    
    for (const [key, value] of Object.entries(updates)) {
      fields.push(`${key} = ?`);
      params.push(typeof value === 'object' ? JSON.stringify(value) : value);
    }
    
    params.push(jobId);
    const sql = `UPDATE quantum_jobs SET ${fields.join(', ')} WHERE id = ?`;
    await this.runQuery(sql, params);
  }

  parseRunData(row) {
    return {
      ...row,
      files: this.safeJsonParse(row.files, []),
      extracted_data: this.safeJsonParse(row.extracted_data, {}),
      synopsis: this.safeJsonParse(row.synopsis, {}),
      targets: this.safeJsonParse(row.targets, []),
      selected_features: this.safeJsonParse(row.selected_features, []),
      candidate_molecules: this.safeJsonParse(row.candidate_molecules, []),
      scored_molecules: this.safeJsonParse(row.scored_molecules, []),
      simulations: this.safeJsonParse(row.simulations, []),
      best_candidates: this.safeJsonParse(row.best_candidates, [])
    };
  }

  parseMoleculeData(row) {
    return {
      ...row,
      properties: this.safeJsonParse(row.properties, {}),
      vqe_trace: this.safeJsonParse(row.vqe_trace, []),
      quantum_metrics: this.safeJsonParse(row.quantum_metrics, {})
    };
  }

  safeJsonParse(jsonString, defaultValue) {
    try {
      return jsonString ? JSON.parse(jsonString) : defaultValue;
    } catch (error) {
      console.error('JSON parse error:', error);
      return defaultValue;
    }
  }

  close() {
    if (this.db) {
      this.db.close((err) => {
        if (err) {
          console.error('Database close error:', err);
        } else {
          console.log('Database connection closed');
        }
      });
    }
  }
}

module.exports = new DatabaseService();