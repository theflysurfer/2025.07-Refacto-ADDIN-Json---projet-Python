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
    
    def analyze_url_patterns(self, data: dict) -> dict:
        """
        Analyse intelligente des patterns d'URLs pour comprendre
        la correspondance excel-app-prod ↔ ra.elyse.energy
        Pattern confirmé: excel-app-prod/.../proxy/TYPE/ID → ra.elyse.energy/default/TYPE/ID
        """
        logger.info("=== ANALYSE PATTERNS D'URLs V2 ===")
        logger.info(f"Dictionnaire analysé: {len(data)} entrées")
        
        # Collecte des URLs par domaine
        ra_urls = []
        excel_urls = []
        unknown_urls = []
        
        # Pattern de construction pour validation
        url_patterns = {}
        
        for key, entry in data.items():
            if isinstance(entry, dict) and 'URL' in entry:
                url = entry['URL']
                sheet_name = entry.get('SheetName', 'N/A')
                
                if 'ra.elyse.energy' in url:
                    # Extraction du pattern: https://ra.elyse.energy/default/TYPE/ID
                    url_parts = url.split('/')
                    if len(url_parts) >= 6:  # https, '', ra.elyse.energy, default, TYPE, ID
                        resource_type = url_parts[4] if len(url_parts) > 4 else 'unknown'
                        resource_id = url_parts[5] if len(url_parts) > 5 else 'unknown'
                        
                        pattern_key = f"https://ra.elyse.energy/default/{resource_type}" + "/{id}"
                        if pattern_key not in url_patterns:
                            url_patterns[pattern_key] = []
                        
                        url_patterns[pattern_key].append({
                            'sheet_id': resource_id,
                            'sheet_name': sheet_name,
                            'full_url': url,
                            'resource_type': resource_type
                        })
                    
                    ra_urls.append({
                        'id': key,
                        'url': url,
                        'sheet_name': sheet_name,
                        'api_url': entry.get('API URL', ''),
                        'field_name': entry.get('Field Name', ''),
                        'field_type': entry.get('Field Type', '')
                    })
                elif 'excel-app-prod' in url:
                    excel_urls.append({
                        'id': key,
                        'url': url,
                        'sheet_name': sheet_name
                    })
                else:
                    unknown_urls.append({
                        'id': key,
                        'url': url,
                        'sheet_name': sheet_name
                    })
        
        logger.info(f"URLs ra.elyse.energy: {len(ra_urls)}")
        logger.info(f"URLs excel-app-prod: {len(excel_urls)}")
        logger.info(f"URLs autres domaines: {len(unknown_urls)}")
        logger.info(f"Patterns URL uniques: {len(url_patterns)}")
        
        # Affichage des patterns découverts
        if url_patterns:
            logger.info("\n=== PATTERNS RA.ELYSE.ENERGY DÉCOUVERTS ===")
            for pattern, examples in url_patterns.items():
                resource_type = examples[0]['resource_type'] if examples else 'unknown'
                logger.info(f"Pattern: {pattern} ({len(examples)} entrées)")
                logger.info(f"  Type ressource: {resource_type}")
                
                # Affichage des premiers exemples
                for ex in examples[:3]:
                    logger.info(f"  ID {ex['sheet_id']} → {ex['sheet_name']}")
                
                if len(examples) > 3:
                    logger.info(f"  ... et {len(examples) - 3} autres")
        
        # Construction de la correspondance intelligente
        url_mapping = {
            'total_entries': len(data),
            'ra_count': len(ra_urls),
            'excel_count': len(excel_urls),
            'unknown_count': len(unknown_urls),
            'ra_patterns': url_patterns,
            'excel_entries': excel_urls[:10],  # Premiers exemples
            'sheet_names_unique': list(set([entry.get('sheet_name', '') for entry in ra_urls + excel_urls if entry.get('sheet_name', '') != 'N/A']))
        }
        
        logger.info(f"\nSheet names uniques trouvés: {len(url_mapping['sheet_names_unique'])}")
        logger.info(f"Total entrées analysées: {url_mapping['total_entries']}")
        
        return url_mapping
    
    def smart_infer_name_from_url(self, target_url: str, url_mapping: dict) -> str:
        """
        Inférence intelligente du nom basée sur la correspondance exacte des URLs
        Pattern: excel-app-prod/.../proxy/TYPE/ID → ra.elyse.energy/default/TYPE/ID
        """
        # Extraction des informations de l'URL cible
        url_parts = target_url.rstrip('/').split('/')
        resource_type = url_parts[-2] if len(url_parts) >= 2 else "unknown"
        resource_id = url_parts[-1] if url_parts else "unknown"
        
        logger.info(f"=== INFÉRENCE INTELLIGENTE V2 ===")
        logger.info(f"URL cible: {target_url}")
        logger.info(f"Type ressource: {resource_type}, ID: {resource_id}")
        
        # Construction de l'URL ra.elyse.energy correspondante
        # excel-app-prod/.../proxy/fiches-techniques/16 → ra.elyse.energy/default/fiches-techniques/16
        ra_url = f"https://ra.elyse.energy/default/{resource_type}/{resource_id}"
        logger.info(f"URL ra.elyse.energy correspondante: {ra_url}")
        
        # Recherche directe dans le mapping des URLs
        ra_patterns = url_mapping.get('ra_patterns', {})
        for pattern, examples in ra_patterns.items():
            for example in examples:
                constructed_url = pattern.replace('{id}', example['sheet_id'])
                if constructed_url == ra_url:
                    sheet_name = example['sheet_name']
                    logger.info(f"CORRESPONDANCE EXACTE TROUVÉE: {ra_url} → {sheet_name}")
                    return self.sanitize_filename(f"{sheet_name}_{resource_id}")
        
        # Recherche dans les sheet names par ID
        sheet_names = url_mapping.get('sheet_names_unique', [])
        for sheet_name in sheet_names:
            # Correspondance par mots-clés intelligents selon le type de ressource
            sheet_lower = sheet_name.lower()
            
            if resource_type == 'fiches-techniques':
                if any(keyword in sheet_lower for keyword in ['technique', 'fiche', 'compression', 'compressor']):
                    logger.info(f"Correspondance par type 'fiches-techniques': {sheet_name}")
                    return self.sanitize_filename(f"{sheet_name}_{resource_id}")
            
            elif resource_type == 'utilities':
                if any(keyword in sheet_lower for keyword in ['utility', 'water', 'cooling', 'heat', 'chiller']):
                    logger.info(f"Correspondance par type 'utilities': {sheet_name}")
                    return self.sanitize_filename(f"{sheet_name}_{resource_id}")
            
            elif resource_type == 'scenarios':
                if any(keyword in sheet_lower for keyword in ['scenario', 'scénario', 'configuration']):
                    logger.info(f"Correspondance par type 'scenarios': {sheet_name}")
                    return self.sanitize_filename(f"{sheet_name}_{resource_id}")
            
            elif resource_type == 'process-units':
                if any(keyword in sheet_lower for keyword in ['process', 'unit', 'équipement', 'equipment']):
                    logger.info(f"Correspondance par type 'process-units': {sheet_name}")
                    return self.sanitize_filename(f"{sheet_name}_{resource_id}")
            
            elif resource_type == 'matching-matrix':
                if any(keyword in sheet_lower for keyword in ['matrix', 'dictionnaire', 'matching']):
                    logger.info(f"Correspondance par type 'matching-matrix': {sheet_name}")
                    return self.sanitize_filename(f"{sheet_name}_{resource_id}")
        
        # Fallback intelligent basé sur le type de ressource
        fallback_mapping = {
            'fiches-techniques': f"Fiches_Techniques_{resource_id}",
            'utilities': f"Utilities_{resource_id}",
            'scenarios': f"Scenarios_{resource_id}",
            'process-units': f"Process_Units_{resource_id}",
            'matching-matrix': f"Dictionnaire_{resource_id}"
        }
        
        if resource_type in fallback_mapping:
            fallback = fallback_mapping[resource_type]
            logger.info(f"Utilisation du fallback intelligent: {fallback}")
            return self.sanitize_filename(fallback)
        
        # Fallback final
        final_fallback = f"{resource_type.replace('-', '_')}_{resource_id}"
        logger.warning(f"Aucune correspondance trouvée, utilisation fallback: {final_fallback}")
        return self.sanitize_filename(final_fallback)
    
    def download_complete_matching_matrix(self, matrix_id: int) -> dict:
        """
        Télécharge la matrice de correspondance COMPLÈTE avec pagination (API Ragic)
        Utilise les paramètres limit + start pour récupérer toutes les données
        """
        url = f"{self.base_url}/matching-matrix/{matrix_id}"
        
        all_data = {}
        page_size = 1000  # Taille optimale par page
        start = 0
        total_entries = 0
        page_count = 0
        
        try:
            logger.info(f"=== TÉLÉCHARGEMENT DICTIONNAIRE COMPLET ID: {matrix_id} ===")
            logger.info(f"URL: {url}")
            logger.info(f"Pagination: {page_size} entrées par page")
            
            while True:
                page_count += 1
                params = {
                    'APIKey': self.api_key,
                    'limit': page_size,
                    'start': start
                }
                
                logger.info(f"Page {page_count}: récupération entries {start} à {start + page_size - 1}")
                
                response = self.session.get(url, params=params, timeout=60)
                response.raise_for_status()
                
                page_data = response.json()
                
                if not page_data or len(page_data) == 0:
                    logger.info(f"Page {page_count}: aucune donnée, arrêt de la pagination")
                    break
                
                # Fusion des données (vérification clés uniques pour éviter écrasement)
                entries_before = len(all_data)
                
                # Vérification des clés dupliquées
                duplicate_keys = set(all_data.keys()) & set(page_data.keys())
                if duplicate_keys:
                    logger.warning(f"Page {page_count}: {len(duplicate_keys)} clés dupliquées détectées (écrasement)")
                    logger.warning(f"Exemples clés dupliquées: {list(duplicate_keys)[:5]}")
                
                all_data.update(page_data)
                entries_in_page = len(page_data)
                entries_after = len(all_data)
                total_entries = entries_after
                
                logger.info(f"Page {page_count}: {entries_in_page} entrées récupérées")
                logger.info(f"Total unique après fusion: {total_entries} (+ {entries_after - entries_before} nouvelles)")
                
                # Si pas de nouvelles entrées ajoutées, c'est probablement la fin
                if entries_after == entries_before:
                    logger.info(f"Page {page_count}: aucune nouvelle entrée, arrêt pagination")
                    break
                
                # Si la page est plus petite que la limite, c'est la dernière
                if entries_in_page < page_size:
                    logger.info(f"Page {page_count}: dernière page (< {page_size} entrées)")
                    break
                
                start += page_size
                
                # Sécurité : éviter les boucles infinies (ajusté pour 2717 entrées = ~3 pages)
                if page_count > 10:  # 10 pages max pour 2717 entrées
                    logger.warning("Plus de 10 pages détectées, arrêt de sécurité")
                    break
            
            # Sauvegarde du dictionnaire complet
            filename = f"dictionnaire_COMPLET_{self.timestamp}.json"
            filepath = os.path.join(self.json_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(all_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"=== DICTIONNAIRE COMPLET SAUVEGARDÉ ===")
            logger.info(f"Fichier: {filename}")
            logger.info(f"Total entrées: {len(all_data)}")
            logger.info(f"Pages récupérées: {page_count}")
            logger.info(f"Taille fichier: {os.path.getsize(filepath) // 1024} KB")
            
            return all_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur lors du téléchargement du dictionnaire {matrix_id}: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Erreur de décodage JSON pour le dictionnaire {matrix_id}: {e}")
            raise
        except Exception as e:
            logger.error(f"Erreur inattendue lors du téléchargement: {e}")
            raise
    
    def download_resource_with_smart_naming(self, resource_type: str, resource_id: int, url_mapping: dict) -> dict:
        """
        Télécharge une ressource avec nommage intelligent basé sur l'analyse des patterns d'URLs
        """
        url = f"{self.base_url}/{resource_type}/{resource_id}"
        params = {'APIKey': self.api_key}
        
        try:
            logger.info(f"=== TÉLÉCHARGEMENT RESSOURCE {resource_type.upper()} ===")
            logger.info(f"ID: {resource_id}, URL: {url}")
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Génération du nom intelligent avec le nouveau système
            inferred_name = self.smart_infer_name_from_url(url, url_mapping)
            filename = f"{inferred_name}_{self.timestamp}.json"
            filepath = os.path.join(self.json_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"=== RESSOURCE SAUVEGARDÉE ===")
            logger.info(f"Fichier: {filename}")
            logger.info(f"Taille: {len(data) if isinstance(data, (list, dict)) else 'structure inconnue'} éléments")
            logger.info(f"Type détecté: {type(data).__name__}")
            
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
    """Fonction principale pour télécharger les JSON avec système intelligent complet"""
    
    # Clé API
    API_KEY = "TnJhNXd3b01Rb3IzOTcyaUhzRStrc3ZWcWNiL1RleWhaOHpyRjA1SVNZQjZzR1VFZnAyb3FaeE1EWGVjcHJSYQ=="
    
    try:
        # Initialisation du downloader
        downloader = SmartJSONDownloader(API_KEY)
        
        logger.info("=== DÉBUT TÉLÉCHARGEMENT INTELLIGENT V2 ===")
        logger.info("Nouvelles fonctionnalités:")
        logger.info("- Pagination complète (API Ragic)")
        logger.info("- Analyse patterns d'URLs ra.elyse.energy ↔ excel-app-prod")
        logger.info("- Inférence intelligente des noms de ressources")
        
        # 1. Téléchargement du dictionnaire COMPLET avec pagination
        logger.info("\n" + "="*60)
        matrix_data = downloader.download_complete_matching_matrix(6)
        downloader.analyze_json_structure(matrix_data, 'dictionnaire_complet')
        
        # 2. Analyse des patterns d'URLs pour compréhension intelligente
        logger.info("\n" + "="*60)
        url_mapping = downloader.analyze_url_patterns(matrix_data)
        
        # 3. Téléchargement des ressources avec nommage intelligent
        logger.info("\n" + "="*60)
        
        # Fiches techniques avec nouveau système
        fiches_data = downloader.download_resource_with_smart_naming(
            'fiches-techniques', 16, url_mapping
        )
        downloader.analyze_json_structure(fiches_data, 'fiches_techniques')
        
        # Autres ressources populaires (si disponibles)
        additional_resources = [
            ('utilities', 10),
            ('scenarios', 5),
            ('process-units', 12)
        ]
        
        for resource_type, resource_id in additional_resources:
            try:
                logger.info(f"\n--- Test ressource {resource_type} ---")
                resource_data = downloader.download_resource_with_smart_naming(
                    resource_type, resource_id, url_mapping
                )
                downloader.analyze_json_structure(resource_data, resource_type)
            except Exception as e:
                logger.warning(f"Ressource {resource_type}/{resource_id} non disponible: {e}")
        
        # 4. Résumé final
        logger.info("\n" + "="*60)
        logger.info("=== TÉLÉCHARGEMENT INTELLIGENT V2 TERMINÉ ===")
        logger.info(f"Dictionnaire complet: {len(matrix_data)} entrées")
        logger.info(f"Patterns analysés: {url_mapping['ra_count']} URLs ra.elyse.energy")
        logger.info(f"Sheet names uniques: {len(url_mapping['sheet_names_unique'])}")
        logger.info(f"Fichiers sauvegardés dans: {downloader.json_dir}")
        logger.info(f"Timestamp de session: {downloader.timestamp}")
        
        # Sauvegarde du mapping pour référence
        mapping_file = os.path.join(downloader.json_dir, f"url_mapping_{downloader.timestamp}.json")
        with open(mapping_file, 'w', encoding='utf-8') as f:
            json.dump(url_mapping, f, indent=2, ensure_ascii=False)
        logger.info(f"Mapping des URLs sauvegardé: url_mapping_{downloader.timestamp}.json")
        
    except Exception as e:
        logger.error(f"Erreur dans main(): {e}")
        raise

if __name__ == "__main__":
    main()
