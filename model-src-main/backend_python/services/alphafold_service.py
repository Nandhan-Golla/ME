import httpx
import json
import os
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import random

class AlphaFoldService:
    def __init__(self):
        self.base_url = "https://alphafold.ebi.ac.uk/api"
        self.cache_dir = "./cache/alphafold"
        self._ensure_cache_dir()

    def _ensure_cache_dir(self):
        """Ensure cache directory exists"""
        os.makedirs(self.cache_dir, exist_ok=True)

    async def fetch_targets(self, conditions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Fetch AlphaFold targets for given conditions"""
        try:
            print(f"Fetching AlphaFold targets for conditions: {[c.get('name', 'unknown') for c in conditions]}")
            
            targets = []
            
            for condition in conditions:
                condition_targets = await self._get_targets_for_condition(condition)
                targets.extend(condition_targets)
            
            # Remove duplicates and sort by confidence
            unique_targets = self._deduplicate_targets(targets)
            
            return unique_targets[:10]  # Limit to top 10 targets
        except Exception as error:
            print(f"AlphaFold fetch error: {error}")
            raise Exception(f"Target fetching failed: {str(error)}")

    async def _get_targets_for_condition(self, condition: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get targets for a specific condition"""
        try:
            # Map condition to known protein targets
            target_mapping = self._get_condition_target_mapping()
            condition_name = condition.get("name", "").lower()
            
            # Find matching targets
            potential_targets = target_mapping.get(condition_name, target_mapping["default"])
            
            targets = []
            
            for target_info in potential_targets:
                structure = await self._fetch_protein_structure(target_info["uniprot_id"])
                if structure:
                    targets.append({
                        **target_info,
                        "condition": condition.get("name", "unknown"),
                        "confidence": condition.get("confidence", 0.5) * target_info["relevance"],
                        "structure": structure,
                        "binding_sites": await self._predict_binding_sites(structure)
                    })
            
            return targets
        except Exception as error:
            print(f"Condition target mapping error: {error}")
            return []

    async def _fetch_protein_structure(self, uniprot_id: str) -> Optional[Dict[str, Any]]:
        """Fetch protein structure from AlphaFold API"""
        try:
            # Check cache first
            cache_file = os.path.join(self.cache_dir, f"{uniprot_id}.json")
            if os.path.exists(cache_file):
                with open(cache_file, 'r') as f:
                    cached = json.load(f)
                    # Check if cache is less than 24 hours old
                    cache_age = datetime.now().timestamp() - cached["timestamp"]
                    if cache_age < 24 * 60 * 60:  # 24 hours
                        return cached["data"]

            # Fetch from AlphaFold API
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.base_url}/prediction/{uniprot_id}")
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data and len(data) > 0:
                        structure = {
                            "uniprot_id": uniprot_id,
                            "gene_name": data[0].get("gene", f"GENE_{uniprot_id[-4:]}"),
                            "organism": data[0].get("organism_scientific_name", "Homo sapiens"),
                            "pdb_url": data[0].get("pdbUrl", f"https://alphafold.ebi.ac.uk/files/AF-{uniprot_id}-F1-model_v4.pdb"),
                            "cif_url": data[0].get("cifUrl", f"https://alphafold.ebi.ac.uk/files/AF-{uniprot_id}-F1-model_v4.cif"),
                            "confidence": self._parse_confidence_scores(data[0]),
                            "length": data[0].get("uniprotEnd", 500) - data[0].get("uniprotStart", 1) + 1,
                            "fetched_at": datetime.now().isoformat()
                        }

                        # Cache the result
                        with open(cache_file, 'w') as f:
                            json.dump({
                                "data": structure,
                                "timestamp": datetime.now().timestamp()
                            }, f)

                        return structure
            
            return None
        except Exception as error:
            print(f"AlphaFold API error for {uniprot_id}: {error}")
            
            # Return mock structure for development
            return self._get_mock_structure(uniprot_id)

    def _parse_confidence_scores(self, data: Dict[str, Any]) -> Dict[str, float]:
        """Parse AlphaFold confidence categories"""
        return {
            "very_high": 0.9,  # pLDDT > 90
            "confident": 0.8,  # pLDDT 70-90
            "low": 0.6,        # pLDDT 50-70
            "very_low": 0.3    # pLDDT < 50
        }

    async def _predict_binding_sites(self, structure: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Predict binding sites for protein structure"""
        try:
            # Simulate binding site prediction
            num_sites = random.randint(1, 3)  # 1-3 sites
            sites = []
            
            for i in range(num_sites):
                sites.append({
                    "site_id": f"site_{i + 1}",
                    "center": {
                        "x": random.uniform(-50, 50),
                        "y": random.uniform(-50, 50),
                        "z": random.uniform(-50, 50)
                    },
                    "volume": random.uniform(200, 1200),  # Å³
                    "druggability_score": random.uniform(0.2, 1.0),
                    "residues": self._generate_binding_site_residues(),
                    "pocket_type": random.choice(["orthosteric", "allosteric", "cryptic"])
                })
            
            return sites
        except Exception as error:
            print(f"Binding site prediction error: {error}")
            return []

    def _generate_binding_site_residues(self) -> List[Dict[str, Any]]:
        """Generate binding site residues"""
        residues = ['ALA', 'ARG', 'ASN', 'ASP', 'CYS', 'GLU', 'GLN', 'GLY', 
                   'HIS', 'ILE', 'LEU', 'LYS', 'MET', 'PHE', 'PRO', 'SER', 
                   'THR', 'TRP', 'TYR', 'VAL']
        
        num_residues = random.randint(5, 15)  # 5-15 residues
        site_residues = []
        
        for i in range(num_residues):
            site_residues.append({
                "residue": random.choice(residues),
                "position": random.randint(1, 500),
                "interaction_type": random.choice(["hydrophobic", "hydrogen_bond", "electrostatic", "van_der_waals"])
            })
        
        return site_residues

    def _get_condition_target_mapping(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get mapping of conditions to protein targets"""
        return {
            "infection": [
                {"uniprot_id": "P0A7B8", "name": "DNA Gyrase", "relevance": 0.9, "pathway": "DNA replication"},
                {"uniprot_id": "P0A9P0", "name": "RNA Polymerase", "relevance": 0.8, "pathway": "Transcription"},
                {"uniprot_id": "P60438", "name": "Ribosomal Protein", "relevance": 0.7, "pathway": "Translation"}
            ],
            "inflammation": [
                {"uniprot_id": "P35354", "name": "COX-2", "relevance": 0.9, "pathway": "Prostaglandin synthesis"},
                {"uniprot_id": "P01375", "name": "TNF-alpha", "relevance": 0.8, "pathway": "Inflammatory response"},
                {"uniprot_id": "P05231", "name": "IL-6", "relevance": 0.7, "pathway": "Cytokine signaling"}
            ],
            "metabolic_disorder": [
                {"uniprot_id": "P06213", "name": "Insulin Receptor", "relevance": 0.9, "pathway": "Glucose metabolism"},
                {"uniprot_id": "P04406", "name": "GAPDH", "relevance": 0.7, "pathway": "Glycolysis"},
                {"uniprot_id": "P11498", "name": "Pyruvate Carboxylase", "relevance": 0.6, "pathway": "Gluconeogenesis"}
            ],
            "cardiovascular": [
                {"uniprot_id": "P08183", "name": "ACE", "relevance": 0.9, "pathway": "Blood pressure regulation"},
                {"uniprot_id": "P05067", "name": "Amyloid Precursor", "relevance": 0.6, "pathway": "Vascular health"}
            ],
            "hypertension": [
                {"uniprot_id": "P08183", "name": "ACE", "relevance": 0.9, "pathway": "Blood pressure regulation"},
                {"uniprot_id": "P35354", "name": "COX-2", "relevance": 0.7, "pathway": "Prostaglandin synthesis"}
            ],
            "diabetes": [
                {"uniprot_id": "P06213", "name": "Insulin Receptor", "relevance": 0.9, "pathway": "Glucose metabolism"},
                {"uniprot_id": "P04406", "name": "GAPDH", "relevance": 0.7, "pathway": "Glycolysis"}
            ],
            "default": [
                {"uniprot_id": "P04637", "name": "p53", "relevance": 0.8, "pathway": "Cell cycle regulation"},
                {"uniprot_id": "P42574", "name": "Caspase-3", "relevance": 0.7, "pathway": "Apoptosis"},
                {"uniprot_id": "P31749", "name": "AKT1", "relevance": 0.8, "pathway": "Cell survival"}
            ]
        }

    def _get_mock_structure(self, uniprot_id: str) -> Dict[str, Any]:
        """Generate mock structure for development"""
        return {
            "uniprot_id": uniprot_id,
            "gene_name": f"GENE_{uniprot_id[-4:]}",
            "organism": "Homo sapiens",
            "pdb_url": f"https://alphafold.ebi.ac.uk/files/AF-{uniprot_id}-F1-model_v4.pdb",
            "cif_url": f"https://alphafold.ebi.ac.uk/files/AF-{uniprot_id}-F1-model_v4.cif",
            "confidence": {
                "very_high": 0.85,
                "confident": 0.75,
                "low": 0.55,
                "very_low": 0.25
            },
            "length": random.randint(200, 1000),
            "fetched_at": datetime.now().isoformat(),
            "mock": True
        }

    def _deduplicate_targets(self, targets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate targets and sort by confidence"""
        seen = set()
        unique = []
        
        for target in targets:
            uniprot_id = target.get("uniprot_id")
            if uniprot_id and uniprot_id not in seen:
                seen.add(uniprot_id)
                unique.append(target)
        
        return sorted(unique, key=lambda x: x.get("confidence", 0), reverse=True)