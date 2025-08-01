"""Téléchargeur intelligent avec nommage automatique - Version refactorisée"""
import json
import os
from datetime import datetime
from typing import Dict, Any

from ..api.client import ElyseAPIClient
from ..utils.filename_utils import FileNameGenerator
from ..utils.url_patterns import URLPatternAnalyzer
from ..core.config import APIConfig, ProjectConfig, MatrixConfig
from ..core.logging_setup import get_module_logger

class SmartDownloader:
    """
    Téléchargeur intelligent avec nommage automatique basé sur l'analyse des patterns URL
    
    Version refactorisée avec séparation des responsabilités et architecture modulaire
    """
    
    def __init__(self, api_config: APIConfig, project_config: ProjectConfig, matrix_config: MatrixConfig):
        """
        Initialise le téléchargeur intelligent
        
        Args:
            api_config: Configuration API
            project_config: Configuration du projet
            matrix_config: Configuration matrice
        """
        self.api_client = ElyseAPIClient(api_config, project_config.logs_dir)
        self.filename_gen = FileNameGenerator(project_config)
        self.url_analyzer = URLPatternAnalyzer()
        self.project_config = project_config
        self.matrix_config = matrix_config
        
        # Logger spécifique au downloader
        self.logger = get_module_logger(__name__, project_config.logs_dir)
        
        # Timestamp unique pour cette session
        self.timestamp = datetime.now().strftime(project_config.timestamp_format)
        
        # Création du dossier json
        os.makedirs(project_config.json_dir, exist_ok=True)
        
        self.logger.info("SmartDownloader initialisé")
        self.logger.info(f"Session timestamp: {self.timestamp}")
    
    def download_complete_dictionary(self) -> Dict[str, Any]:
        """
        Télécharge le dictionnaire complet avec validation du nombre d'entrées
        Utilise la configuration matrix_config pour les paramètres
        
        Returns:
            Dictionnaire complet avec toutes les entrées
        """
        matrix_id = self.matrix_config.matrix_id
        expected_count = self.matrix_config.expected_entries
        self.logger.info(f"=== TÉLÉCHARGEMENT DICTIONNAIRE COMPLET ===")
        self.logger.info(f"ID matrice: {matrix_id}, Entrées attendues: {expected_count}")
        
        # Tentative de récupération directe avec limite élevée
        try:
            data = self.api_client.get(
                f"matching-matrix/{matrix_id}",
                {'limit': 3000, 'start': 0}
            )
        except Exception as e:
            self.logger.error(f"Erreur récupération directe: {e}")
            # Fallback: récupération avec pagination
            self.logger.info("Basculement vers récupération paginée")
            data = self.api_client.get_with_pagination(
                f"matching-matrix/{matrix_id}",
                limit=1000,
                max_entries=expected_count
            )
        
        # Validation du nombre d'entrées
        actual_count = len(data)
        self.logger.info(f"Entrées récupérées: {actual_count}")
        
        if actual_count != expected_count:
            if actual_count < expected_count:
                self.logger.warning(f"⚠️ ATTENTION: Seulement {actual_count}/{expected_count} entrées récupérées")
            else:
                self.logger.info(f"ℹ️ INFO: {actual_count} entrées récupérées (plus que les {expected_count} attendues)")
        else:
            self.logger.info("✅ SUCCÈS: Nombre exact d'entrées récupéré")
        
        # Validation de la structure
        if data and isinstance(data, dict):
            first_key = list(data.keys())[0]
            last_key = list(data.keys())[-1]
            self.logger.info(f"Range des IDs: {first_key} → {last_key}")
        
        # Sauvegarde avec nommage intelligent
        filename = self.filename_gen.generate_timestamped_name("dictionnaire", self.timestamp)
        self._save_json_data(data, filename)
        
        self.logger.info(f"=== DICTIONNAIRE SAUVEGARDÉ ===")
        self.logger.info(f"Fichier: {filename}.json")
        self.logger.info(f"Total entrées: {len(data)}")
        
        return data
    
    def download_resource_with_smart_naming(
        self, 
        resource_type: str, 
        resource_id: int, 
        url_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Télécharge une ressource avec nommage intelligent basé sur l'analyse des patterns
        
        Args:
            resource_type: Type de ressource (ex: "fiches-techniques")
            resource_id: ID de la ressource
            url_analysis: Résultat de l'analyse des patterns d'URLs
            
        Returns:
            Données de la ressource téléchargée
        """
        self.logger.info(f"=== TÉLÉCHARGEMENT RESSOURCE ===")
        self.logger.info(f"Type: {resource_type}, ID: {resource_id}")
        
        # Téléchargement de la ressource
        try:
            data = self.api_client.get(f"{resource_type}/{resource_id}")
        except Exception as e:
            self.logger.error(f"Erreur téléchargement {resource_type}/{resource_id}: {e}")
            raise
        
        # Génération du nom intelligent
        target_url = f"{resource_type}/{resource_id}"
        inferred_name = self.url_analyzer.infer_name_from_url(target_url, url_analysis)
        
        self.logger.info(f"Nom inféré: {inferred_name}")
        
        # Génération du nom de fichier avec timestamp
        filename = self.filename_gen.generate_timestamped_name(inferred_name, self.timestamp)
        
        # Sauvegarde
        self._save_json_data(data, filename)
        
        self.logger.info(f"=== RESSOURCE SAUVEGARDÉE ===")
        self.logger.info(f"Fichier: {filename}.json")
        self.logger.info(f"Taille: {len(data) if isinstance(data, (list, dict)) else 'Structure inconnue'} éléments")
        
        return data
    
    def _save_json_data(self, data: Dict[str, Any], filename: str) -> None:
        """
        Sauvegarde les données JSON avec gestion d'erreurs
        
        Args:
            data: Données à sauvegarder
            filename: Nom du fichier (sans extension)
        """
        filepath = self.filename_gen.get_full_path(filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            # Informations sur le fichier créé
            file_size = os.path.getsize(filepath) // 1024
            self.logger.info(f"Fichier sauvegardé: {os.path.basename(filepath)} ({file_size} KB)")
            
        except Exception as e:
            self.logger.error(f"Erreur sauvegarde {filepath}: {e}")
            raise
    
    def analyze_json_structure(self, data: Dict[str, Any], name: str) -> Dict[str, Any]:
        """
        Analyse la structure du JSON téléchargé
        
        Args:
            data: Données JSON à analyser
            name: Nom descriptif des données
            
        Returns:
            Informations sur la structure
        """
        self.logger.info(f"=== ANALYSE STRUCTURE {name.upper()} ===")
        
        structure_info = {
            'name': name,
            'type': type(data).__name__,
            'size': len(data) if isinstance(data, (list, dict)) else 'N/A'
        }
        
        if isinstance(data, list):
            structure_info['list_info'] = {
                'length': len(data),
                'first_item_type': type(data[0]).__name__ if data else 'Empty'
            }
            
            if data and isinstance(data[0], dict):
                structure_info['list_info']['first_item_keys'] = list(data[0].keys())
                
            self.logger.info(f"Type: Liste avec {len(data)} éléments")
            
        elif isinstance(data, dict):
            structure_info['dict_info'] = {
                'keys_count': len(data),
                'sample_keys': list(data.keys())[:10] if len(data) > 10 else list(data.keys())
            }
            
            self.logger.info(f"Type: Dictionnaire avec {len(data)} clés")
            if len(data) <= 10:
                self.logger.info(f"Clés: {list(data.keys())}")
            else:
                self.logger.info(f"Premières clés: {list(data.keys())[:10]}...")
        else:
            self.logger.info(f"Type: {type(data)}")
        
        return structure_info
