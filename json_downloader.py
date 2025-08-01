import requests
import json
import os
from datetime import datetime
import logging

# Configuration du logging
def setup_logging():
    """Configure le système de logging centralisé"""
    log_dir = os.path.join(os.path.dirname(__file__), 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    log_file = os.path.join(log_dir, 'json_downloader.log')
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, mode='w', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

class JSONDownloader:
    """
    Classe pour télécharger les données JSON brutes depuis les APIs ELYSE ENERGY
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://excel-app-prod-86675707137.europe-west9.run.app/api/v1/proxy"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'ELYSE-ENERGY-JSON-Downloader/1.0',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
        
        # Création du dossier json
        self.json_dir = os.path.join(os.path.dirname(__file__), 'json')
        os.makedirs(self.json_dir, exist_ok=True)
        
        logger.info("JSONDownloader initialisé")
    
    def download_matching_matrix(self, matrix_id: int) -> dict:
        """
        Télécharge la matrice de correspondance et sauvegarde en JSON
        """
        url = f"{self.base_url}/matching-matrix/{matrix_id}"
        params = {'APIKey': self.api_key}
        
        try:
            logger.info(f"Téléchargement matrice ID: {matrix_id}")
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Sauvegarde du JSON brut
            filename = f"matrix_{matrix_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = os.path.join(self.json_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Matrice {matrix_id} sauvegardée: {filename}")
            logger.info(f"Nombre d'éléments: {len(data) if isinstance(data, list) else 'objet unique'}")
            
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur lors du téléchargement de la matrice {matrix_id}: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Erreur de décodage JSON pour la matrice {matrix_id}: {e}")
            raise
    
    def download_fiches_techniques(self, fiche_id: int) -> dict:
        """
        Télécharge les fiches techniques et sauvegarde en JSON
        """
        url = f"{self.base_url}/fiches-techniques/{fiche_id}"
        params = {'APIKey': self.api_key}
        
        try:
            logger.info(f"Téléchargement fiche technique ID: {fiche_id}")
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Sauvegarde du JSON brut
            filename = f"fiches_{fiche_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = os.path.join(self.json_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Fiche technique {fiche_id} sauvegardée: {filename}")
            logger.info(f"Nombre d'éléments: {len(data) if isinstance(data, list) else 'objet unique'}")
            
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur lors du téléchargement de la fiche {fiche_id}: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Erreur de décodage JSON pour la fiche {fiche_id}: {e}")
            raise
    
    def analyze_json_structure(self, data: dict, name: str):
        """
        Analyse la structure du JSON téléchargé
        """
        logger.info(f"=== ANALYSE STRUCTURE {name.upper()} ===")
        
        if isinstance(data, list):
            logger.info(f"Type: Liste avec {len(data)} éléments")
            if len(data) > 0:
                first_item = data[0]
                if isinstance(first_item, dict):
                    logger.info(f"Clés du premier élément: {list(first_item.keys())}")
        elif isinstance(data, dict):
            logger.info(f"Type: Dictionnaire avec {len(data)} clés")
            logger.info(f"Clés principales: {list(data.keys())}")
        else:
            logger.info(f"Type: {type(data)}")

def main():
    """Fonction principale pour télécharger les JSON"""
    
    # Clé API
    API_KEY = "TnJhNXd3b01Rb3IzOTcyaUhzRStrc3ZWcWNiL1RleWhaOHpyRjA1SVNZQjZzR1VFZnAyb3FaeE1EWGVjcHJSYQ=="
    
    try:
        # Initialisation du downloader
        downloader = JSONDownloader(API_KEY)
        
        logger.info("=== DÉBUT TÉLÉCHARGEMENT JSON ===")
        
        # Téléchargement de la matrice
        matrix_data = downloader.download_matching_matrix(6)
        downloader.analyze_json_structure(matrix_data, 'matrix')
        
        # Téléchargement des fiches techniques  
        fiches_data = downloader.download_fiches_techniques(16)
        downloader.analyze_json_structure(fiches_data, 'fiches')
        
        logger.info("=== TÉLÉCHARGEMENT TERMINÉ ===")
        logger.info(f"Fichiers sauvegardés dans: {downloader.json_dir}")
        
    except Exception as e:
        logger.error(f"Erreur dans main(): {e}")
        raise

if __name__ == "__main__":
    main()
