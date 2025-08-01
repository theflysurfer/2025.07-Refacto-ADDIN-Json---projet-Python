"""Client API base pour ELYSE ENERGY"""
import requests
import json
from typing import Dict, Any, Optional
from ..core.config import APIConfig
from ..core.logging_setup import get_module_logger

class ElyseAPIClient:
    """
    Client API réutilisable pour toutes les interactions avec l'API ELYSE ENERGY
    
    Centralise la gestion des requêtes HTTP, authentification, gestion d'erreurs
    """
    
    def __init__(self, config: APIConfig, logs_dir: str):
        """
        Initialise le client API
        
        Args:
            config: Configuration API (clé, URL base, timeouts, etc.)
            logs_dir: Répertoire pour les logs
        """
        self.config = config
        self.logger = get_module_logger(__name__, logs_dir)
        self.session = self._create_session()
        
        self.logger.info("Client API ELYSE ENERGY initialisé")
        self.logger.info(f"URL de base: {config.base_url}")
    
    def _create_session(self) -> requests.Session:
        """Crée une session HTTP configurée avec les headers appropriés"""
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'ELYSE-ENERGY-Client/2.0',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
        return session
    
    def get(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Effectue une requête GET avec gestion d'erreurs complète
        
        Args:
            endpoint: Endpoint API (ex: "matching-matrix/6")
            params: Paramètres additionnels (l'API key est ajoutée automatiquement)
            
        Returns:
            Données JSON de la réponse
            
        Raises:
            requests.exceptions.RequestException: Erreurs HTTP
            json.JSONDecodeError: Erreurs de décodage JSON
        """
        url = f"{self.config.base_url}/{endpoint.lstrip('/')}"
        params = params or {}
        params['APIKey'] = self.config.api_key
        
        try:
            self.logger.info(f"Requête GET: {endpoint}")
            response = self.session.get(
                url, 
                params=params, 
                timeout=self.config.timeout
            )
            response.raise_for_status()
            
            data = response.json()
            data_size = len(data) if isinstance(data, (list, dict)) else 'Structure inconnue'
            self.logger.info(f"Réponse reçue: {data_size} éléments")
            
            return data
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Erreur HTTP pour {endpoint}: {e}")
            raise
        except json.JSONDecodeError as e:
            self.logger.error(f"Erreur décodage JSON pour {endpoint}: {e}")
            raise
    
    def get_with_pagination(self, endpoint: str, limit: int = 1000, max_entries: Optional[int] = None) -> Dict[str, Any]:
        """
        Récupère des données avec gestion de pagination automatique
        
        Args:
            endpoint: Endpoint API
            limit: Nombre d'entrées par page
            max_entries: Nombre maximum d'entrées à récupérer (None = toutes)
            
        Returns:
            Toutes les données fusionnées
        """
        all_data = {}
        start = 0
        page_count = 0
        
        self.logger.info(f"Début récupération paginée: {endpoint}")
        
        while True:
            page_count += 1
            params = {'limit': limit, 'start': start}
            
            try:
                page_data = self.get(endpoint, params)
                
                if not page_data:
                    self.logger.info(f"Page {page_count} vide, fin de récupération")
                    break
                
                # Fusion des données (avec vérification des doublons)
                overlapping_keys = set(all_data.keys()) & set(page_data.keys())
                if overlapping_keys:
                    self.logger.warning(f"Page {page_count}: {len(overlapping_keys)} clés en doublon détectées")
                
                all_data.update(page_data)
                
                self.logger.info(f"Page {page_count}: {len(page_data)} entrées, total: {len(all_data)}")
                
                # Vérification condition d'arrêt
                if max_entries and len(all_data) >= max_entries:
                    self.logger.info(f"Limite {max_entries} atteinte")
                    break
                
                if len(page_data) < limit:
                    self.logger.info("Dernière page atteinte")
                    break
                
                start += limit
                
            except Exception as e:
                self.logger.error(f"Erreur page {page_count}: {e}")
                break
        
        self.logger.info(f"Récupération terminée: {len(all_data)} entrées au total")
        return all_data
