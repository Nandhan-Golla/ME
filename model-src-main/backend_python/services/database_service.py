import aiosqlite
import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from models.schemas import RunCreate, RunUpdate

class DatabaseService:
    def __init__(self):
        self.db_path = "./data/qvedha.db"
        self._ensure_data_dir()

    def _ensure_data_dir(self):
        """Ensure data directory exists"""
        data_dir = os.path.dirname(self.db_path)
        os.makedirs(data_dir, exist_ok=True)

    async def initialize(self):
        """Initialize database and create tables"""
        async with aiosqlite.connect(self.db_path) as db:
            await self._create_tables(db)
            await db.commit()
        print("Database initialized successfully")

    async def _create_tables(self, db: aiosqlite.Connection):
        """Create database tables"""
        tables = [
            # Runs table - main pipeline executions
            """CREATE TABLE IF NOT EXISTS runs (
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
                extracted_patient_data TEXT, -- JSON of patient data
                virtual_twin_analysis TEXT, -- JSON of virtual twin analysis
                created_at TEXT NOT NULL,
                updated_at TEXT
            )""",

            # Molecules table - individual molecule records
            """CREATE TABLE IF NOT EXISTS molecules (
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
            )""",

            # VQE traces table - detailed quantum optimization data
            """CREATE TABLE IF NOT EXISTS vqe_traces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                molecule_id TEXT NOT NULL,
                iteration INTEGER NOT NULL,
                energy REAL NOT NULL,
                parameters TEXT, -- JSON array of variational parameters
                gradient_norm REAL,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (molecule_id) REFERENCES molecules (id)
            )""",

            # Chat history table - researcher interactions
            """CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                message TEXT NOT NULL,
                response TEXT NOT NULL,
                context TEXT, -- JSON of conversation context
                timestamp TEXT NOT NULL,
                FOREIGN KEY (run_id) REFERENCES runs (id)
            )""",

            # Quantum jobs table - track quantum computations
            """CREATE TABLE IF NOT EXISTS quantum_jobs (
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
            )"""
        ]

        for table in tables:
            await db.execute(table)

    async def create_run(self, run_data: RunCreate) -> Dict[str, Any]:
        """Create a new run record"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """INSERT INTO runs (id, status, files, created_at) 
                   VALUES (?, ?, ?, ?)""",
                (
                    run_data.id,
                    run_data.status,
                    json.dumps(run_data.files),
                    run_data.created_at
                )
            )
            await db.commit()
        
        return await self.get_run(run_data.id)

    async def get_run(self, run_id: str) -> Optional[Dict[str, Any]]:
        """Get run by ID"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM runs WHERE id = ?", (run_id,)) as cursor:
                row = await cursor.fetchone()
                
                if row:
                    return self._parse_run_data(dict(row))
                return None

    async def get_all_runs(self) -> List[Dict[str, Any]]:
        """Get all runs ordered by creation date"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM runs ORDER BY created_at DESC") as cursor:
                rows = await cursor.fetchall()
                return [self._parse_run_data(dict(row)) for row in rows]

    async def update_run(self, run_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update run with new data"""
        if not updates:
            return await self.get_run(run_id)
        
        # Prepare update fields and values
        fields = []
        values = []
        
        for key, value in updates.items():
            fields.append(f"{key} = ?")
            if isinstance(value, (dict, list)):
                values.append(json.dumps(value))
            else:
                values.append(value)
        
        # Add updated_at timestamp
        fields.append("updated_at = ?")
        values.append(datetime.now().isoformat())
        values.append(run_id)

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                f"UPDATE runs SET {', '.join(fields)} WHERE id = ?",
                values
            )
            await db.commit()
        
        return await self.get_run(run_id)

    async def create_molecule(self, molecule_data: Dict[str, Any]) -> str:
        """Create a new molecule record"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """INSERT INTO molecules (
                    id, run_id, smiles, name, properties, vqe_energy, vqe_trace, 
                    score, lambda, lambda_uncertainty, quantum_metrics, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    molecule_data["id"],
                    molecule_data["run_id"],
                    molecule_data["smiles"],
                    molecule_data.get("name"),
                    json.dumps(molecule_data.get("properties", {})),
                    molecule_data.get("vqe_energy"),
                    json.dumps(molecule_data.get("vqe_trace", [])),
                    molecule_data.get("score"),
                    molecule_data.get("lambda"),
                    molecule_data.get("lambda_uncertainty"),
                    json.dumps(molecule_data.get("quantum_metrics", {})),
                    molecule_data["created_at"]
                )
            )
            await db.commit()
        
        return molecule_data["id"]

    async def get_molecules_by_run(self, run_id: str) -> List[Dict[str, Any]]:
        """Get molecules for a specific run"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM molecules WHERE run_id = ? ORDER BY score DESC", 
                (run_id,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [self._parse_molecule_data(dict(row)) for row in rows]

    async def save_vqe_trace(self, molecule_id: str, trace: List[Dict[str, Any]]):
        """Save VQE optimization trace"""
        async with aiosqlite.connect(self.db_path) as db:
            for point in trace:
                await db.execute(
                    """INSERT INTO vqe_traces (
                        molecule_id, iteration, energy, parameters, gradient_norm, timestamp
                    ) VALUES (?, ?, ?, ?, ?, ?)""",
                    (
                        molecule_id,
                        point["iteration"],
                        point["energy"],
                        json.dumps(point["parameters"]),
                        point["gradient_norm"],
                        datetime.now().isoformat()
                    )
                )
            await db.commit()

    async def get_vqe_trace(self, molecule_id: str) -> List[Dict[str, Any]]:
        """Get VQE trace for a molecule"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM vqe_traces WHERE molecule_id = ? ORDER BY iteration", 
                (molecule_id,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [
                    {
                        "iteration": row["iteration"],
                        "energy": row["energy"],
                        "parameters": json.loads(row["parameters"]),
                        "gradient_norm": row["gradient_norm"],
                        "timestamp": row["timestamp"]
                    }
                    for row in rows
                ]

    async def save_chat_message(self, run_id: Optional[str], message: str, response: str, context: Optional[Dict[str, Any]]):
        """Save chat message and response"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """INSERT INTO chat_history (run_id, message, response, context, timestamp) 
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    run_id,
                    message,
                    response,
                    json.dumps(context or {}),
                    datetime.now().isoformat()
                )
            )
            await db.commit()

    async def get_chat_history(self, run_id: str) -> List[Dict[str, Any]]:
        """Get chat history for a run"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM chat_history WHERE run_id = ? ORDER BY timestamp", 
                (run_id,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [
                    {
                        "id": row["id"],
                        "message": row["message"],
                        "response": row["response"],
                        "context": json.loads(row["context"] or "{}"),
                        "timestamp": row["timestamp"]
                    }
                    for row in rows
                ]

    async def create_quantum_job(self, job_data: Dict[str, Any]):
        """Create a quantum job record"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """INSERT INTO quantum_jobs (
                    id, run_id, job_type, status, backend, parameters, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    job_data["id"],
                    job_data["run_id"],
                    job_data["job_type"],
                    job_data["status"],
                    job_data["backend"],
                    json.dumps(job_data["parameters"]),
                    job_data["created_at"]
                )
            )
            await db.commit()

    async def update_quantum_job(self, job_id: str, updates: Dict[str, Any]):
        """Update quantum job status and results"""
        fields = []
        values = []
        
        for key, value in updates.items():
            fields.append(f"{key} = ?")
            if isinstance(value, (dict, list)):
                values.append(json.dumps(value))
            else:
                values.append(value)
        
        values.append(job_id)

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                f"UPDATE quantum_jobs SET {', '.join(fields)} WHERE id = ?",
                values
            )
            await db.commit()

    def _parse_run_data(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """Parse run data from database row"""
        return {
            **row,
            "files": self._safe_json_parse(row.get("files"), []),
            "extracted_data": self._safe_json_parse(row.get("extracted_data"), {}),
            "synopsis": self._safe_json_parse(row.get("synopsis"), {}),
            "targets": self._safe_json_parse(row.get("targets"), []),
            "selected_features": self._safe_json_parse(row.get("selected_features"), []),
            "candidate_molecules": self._safe_json_parse(row.get("candidate_molecules"), []),
            "scored_molecules": self._safe_json_parse(row.get("scored_molecules"), []),
            "simulations": self._safe_json_parse(row.get("simulations"), []),
            "best_candidates": self._safe_json_parse(row.get("best_candidates"), []),
            "extracted_patient_data": self._safe_json_parse(row.get("extracted_patient_data"), {}),
            "virtual_twin_analysis": self._safe_json_parse(row.get("virtual_twin_analysis"), {})
        }

    def _parse_molecule_data(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """Parse molecule data from database row"""
        return {
            **row,
            "properties": self._safe_json_parse(row.get("properties"), {}),
            "vqe_trace": self._safe_json_parse(row.get("vqe_trace"), []),
            "quantum_metrics": self._safe_json_parse(row.get("quantum_metrics"), {})
        }

    def _safe_json_parse(self, json_string: Optional[str], default_value: Any) -> Any:
        """Safely parse JSON string with fallback"""
        if not json_string:
            return default_value
        
        try:
            return json.loads(json_string)
        except (json.JSONDecodeError, TypeError) as error:
            print(f"JSON parse error: {error}")
            return default_value

    async def close(self):
        """Close database connection (if needed for cleanup)"""
        # aiosqlite handles connection cleanup automatically
        pass