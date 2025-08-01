import requests
import json
import os
from datetime import datetime
import logging
import re
from collections import Counter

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

class SmartJSONDownloader:
    """
    Classe pour télécharger les données JSON avec nommage intelligent
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://excel-app-prod-86675707137.europe-west9.run.app/api/v1/proxy"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'ELYSE-ENERGY-Smart-Downloader/1.0',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
        
        # Création du dossier json
        self.json_dir = os.path.join(os.path.dirname(__file__), 'json')
        os.makedirs(self.json_dir, exist_ok=True)
        
        # Timestamp unique pour cette session
        self.timestamp = datetime.now().strftime('%Y.%m.%d_%H.%M.%S')
        
        logger.info("SmartJSONDownloader initialisé")
    
    def sanitize_filename(self, name: str) -> str:
        """
        Nettoie un nom pour qu'il soit utilisable comme nom de fichier
        """
        # Remplace les caractères non autorisés par des underscores
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', name)
        # Remplace les espaces par des underscores
        sanitized = re.sub(r'\s+', '_', sanitized)
        # Supprime les caractères spéciaux en début/fin
        sanitized = sanitized.strip('._-')
        # Limite la longueur
        if len(sanitized) > 50:
            sanitized = sanitized[:50]
        
        return sanitized
    
    def extract_sheet_names_from_dictionary(self, data: dict) -> dict:
        """
        Extrait les noms de sheets depuis le dictionnaire matrix
        """
        sheet_urls = {}
        
        for key, entry in data.items():
            if isinstance(entry, dict) and 'URL' in entry and 'SheetName' in entry:
                url = entry['URL']
                sheet_name = entry['SheetName']
                
                if url not in sheet_urls:
                    sheet_urls[url] = sheet_name
        
        logger.info(f"Sheets trouvées dans le dictionnaire: {len(sheet_urls)} URLs uniques")
        for url, name in list(sheet_urls.items())[:5]:  # Affiche les 5 premiers
            logger.info(f"  {url} -> {name}")
        
        return sheet_urls
    
    def infer_name_from_url(self, target_url: str, sheet_mapping: dict, resource_type: str = "") -> str:
        """
        Infère le nom depuis l'URL en utilisant le mapping des sheets
        """
        # Extraction de l'ID de la ressource depuis l'URL
        url_parts = target_url.rstrip('/').split('/')
        resource_id = url_parts[-1] if url_parts else "unknown"
        resource_name = url_parts[-2] if len(url_parts) >= 2 else "unknown"
        
        logger.info(f"Analyse URL: {target_url}")
        logger.info(f"Resource type: {resource_name}, ID: {resource_id}")
        
        # Cherche une correspondance directe par ID
        for sheet_url, sheet_name in sheet_mapping.items():
            sheet_parts = sheet_url.rstrip('/').split('/')
            sheet_id = sheet_parts[-1] if sheet_parts else ""
            
            if sheet_id == resource_id:
                logger.info(f"Correspondance par ID trouvée: {target_url} -> {sheet_name}")
                return self.sanitize_filename(sheet_name)
        
        # Cherche une correspondance par nom de ressource
        resource_keywords = {
            'fiches-techniques': ['fiches', 'technique', 'compressor', 'compression'],
            'matching-matrix': ['matrix', 'matching', 'dictionnaire'],
            'utilities': ['utilities', 'water', 'heat', 'cooling', 'chiller']
        }
        
        if resource_name in resource_keywords:
            keywords = resource_keywords[resource_name]
            for sheet_url, sheet_name in sheet_mapping.items():
                sheet_name_lower = sheet_name.lower()
                if any(keyword in sheet_name_lower for keyword in keywords):
                    logger.info(f"Correspondance par mot-clé trouvée: {target_url} -> {sheet_name}")
                    return self.sanitize_filename(sheet_name)
        
        # Nommage intelligent basé sur le type de ressource
        name_mapping = {
            'fiches-techniques': f"fiches_techniques_{resource_id}",
            'matching-matrix': f"dictionnaire_{resource_id}",
            'utilities': f"utilities_{resource_id}",
        }
        
        if resource_name in name_mapping:
            intelligent_name = name_mapping[resource_name]
            logger.info(f"Nom intelligent généré: {target_url} -> {intelligent_name}")
            return intelligent_name
        
        # Fallback générique
        logger.warning(f"Aucune correspondance trouvée pour {target_url}")
        return f"resource_{resource_id}"
    
    def download_matching_matrix(self, matrix_id: int) -> dict:
        """
        Télécharge la matrice de correspondance (dictionnaire)
        """
        url = f"{self.base_url}/matching-matrix/{matrix_id}"
        params = {'APIKey': self.api_key}
        
        try:
            logger.info(f"Téléchargement dictionnaire ID: {matrix_id}")
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Nom fixe pour le dictionnaire
            filename = f"dictionnaire_{self.timestamp}.json"
            filepath = os.path.join(self.json_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Dictionnaire sauvegardé: {filename}")
            logger.info(f"Nombre d'entrées: {len(data) if isinstance(data, dict) else 'structure inconnue'}")
            
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur lors du téléchargement du dictionnaire {matrix_id}: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Erreur de décodage JSON pour le dictionnaire {matrix_id}: {e}")
            raise
    
    def download_resource_with_smart_naming(self, resource_type: str, resource_id: int, sheet_mapping: dict) -> dict:
        """
        Télécharge une ressource avec nommage intelligent basé sur le mapping
        """
        url = f"{self.base_url}/{resource_type}/{resource_id}"
        params = {'APIKey': self.api_key}
        
        try:
            logger.info(f"Téléchargement {resource_type} ID: {resource_id}")
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Génération du nom intelligent
            inferred_name = self.infer_name_from_url(url, sheet_mapping)
            filename = f"{inferred_name}_{self.timestamp}.json"
            filepath = os.path.join(self.json_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"{resource_type} sauvegardé: {filename}")
            logger.info(f"Nombre d'éléments: {len(data) if isinstance(data, (list, dict)) else 'structure inconnue'}")
            
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur lors du téléchargement {resource_type} {resource_id}: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Erreur de décodage JSON pour {resource_type} {resource_id}: {e}")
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
            if len(data) <= 10:
                logger.info(f"Clés: {list(data.keys())}")
            else:
                sample_keys = list(data.keys())[:10]
                logger.info(f"Premières clés: {sample_keys}...")
        else:
            logger.info(f"Type: {type(data)}")

def main():
    """Fonction principale pour télécharger les JSON avec nommage intelligent"""
    
    # Clé API
    API_KEY = "TnJhNXd3b01Rb3IzOTcyaUhzRStrc3ZWcWNiL1RleWhaOHpyRjA1SVNZQjZzR1VFZnAyb3FaeE1EWGVjcHJSYQ=="
    
    try:
        # Initialisation du downloader
        downloader = SmartJSONDownloader(API_KEY)
        
        logger.info("=== DÉBUT TÉLÉCHARGEMENT INTELLIGENT ===")
        
        # 1. Téléchargement du dictionnaire (matrice)
        matrix_data = downloader.download_matching_matrix(6)
        downloader.analyze_json_structure(matrix_data, 'dictionnaire')
        
        # 2. Extraction du mapping des sheets
        sheet_mapping = downloader.extract_sheet_names_from_dictionary(matrix_data)
        
        # 3. Téléchargement des fiches techniques avec nom intelligent
        fiches_data = downloader.download_resource_with_smart_naming(
            'fiches-techniques', 16, sheet_mapping
        )
        downloader.analyze_json_structure(fiches_data, 'fiches')
        
        logger.info("=== TÉLÉCHARGEMENT INTELLIGENT TERMINÉ ===")
        logger.info(f"Fichiers sauvegardés dans: {downloader.json_dir}")
        logger.info(f"Timestamp de session: {downloader.timestamp}")
        
    except Exception as e:
        logger.error(f"Erreur dans main(): {e}")
        raise

if __name__ == "__main__":
    main()
