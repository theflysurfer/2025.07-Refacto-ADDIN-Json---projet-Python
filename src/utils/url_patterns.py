"""Analyse des patterns d'URLs et correspondance intelligente"""
import re
from typing import Dict, Any, List, Tuple
from collections import Counter

class URLPatternAnalyzer:
    """
    Analyseur de patterns d'URLs pour la correspondance intelligente
    entre excel-app-prod et ra.elyse.energy
    """
    
    def __init__(self):
        # Patterns de correspondance confirmés
        self.url_patterns = {
            'excel_to_ra': {
                'base_pattern': 'excel-app-prod/.../proxy/{resource_type}/{resource_id}',
                'target_pattern': 'ra.elyse.energy/default/{resource_type}/{resource_id}'
            }
        }
        
        # Mapping intelligent des types de ressources vers noms potentiels
        self.resource_type_keywords = {
            'fiches-techniques': ['technique', 'fiche', 'compression', 'compressor', 'equipment'],
            'utilities': ['utility', 'water', 'cooling', 'heat', 'chiller', 'treatment'],
            'scenarios': ['scenario', 'scénario', 'configuration', 'tech'],
            'process-units': ['process', 'unit', 'équipement', 'equipment', 'list'],
            'matching-matrix': ['matrix', 'dictionnaire', 'matching', 'dictionary']
        }
    
    def analyze_patterns(self, dictionary_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyse les patterns d'URLs dans le dictionnaire pour comprendre
        la correspondance excel-app-prod ↔ ra.elyse.energy
        
        Args:
            dictionary_data: Dictionnaire complet des données
            
        Returns:
            Analyse des patterns avec correspondances découvertes
        """
        analysis = {
            'total_entries': len(dictionary_data),
            'ra_patterns': {},
            'excel_patterns': {},
            'sheet_names_by_type': {},
            'url_correspondences': []
        }
        
        # Classification des URLs par domaine
        ra_urls = []
        excel_urls = []
        
        for key, entry in dictionary_data.items():
            if not isinstance(entry, dict) or 'URL' not in entry:
                continue
            
            url = entry['URL']
            sheet_name = entry.get('SheetName', 'N/A')
            
            if 'ra.elyse.energy' in url:
                # Extraction du pattern ra.elyse.energy
                url_parts = url.split('/')
                if len(url_parts) >= 6:
                    resource_type = url_parts[4] if len(url_parts) > 4 else 'unknown'
                    resource_id = url_parts[5] if len(url_parts) > 5 else 'unknown'
                    
                    ra_urls.append({
                        'entry_id': key,
                        'url': url,
                        'sheet_name': sheet_name,
                        'resource_type': resource_type,
                        'resource_id': resource_id
                    })
            
            elif 'excel-app-prod' in url:
                excel_urls.append({
                    'entry_id': key,
                    'url': url,
                    'sheet_name': sheet_name
                })
        
        # Analyse des patterns ra.elyse.energy
        for ra_entry in ra_urls:
            resource_type = ra_entry['resource_type']
            if resource_type not in analysis['ra_patterns']:
                analysis['ra_patterns'][resource_type] = []
            
            analysis['ra_patterns'][resource_type].append({
                'id': ra_entry['resource_id'],
                'sheet_name': ra_entry['sheet_name'],
                'full_url': ra_entry['url']
            })
        
        # Organisation des sheet names par type de ressource
        for resource_type, entries in analysis['ra_patterns'].items():
            unique_sheets = list(set([e['sheet_name'] for e in entries if e['sheet_name'] != 'N/A']))
            analysis['sheet_names_by_type'][resource_type] = unique_sheets
        
        analysis['summary'] = {
            'ra_urls_count': len(ra_urls),
            'excel_urls_count': len(excel_urls),
            'resource_types_found': list(analysis['ra_patterns'].keys()),
            'total_unique_sheets': len(set([entry['sheet_name'] for entry in ra_urls if entry['sheet_name'] != 'N/A']))
        }
        
        return analysis
    
    def infer_name_from_url(self, target_url: str, url_analysis: Dict[str, Any]) -> str:
        """
        Inférence intelligente du nom basée sur l'analyse des patterns d'URLs
        
        Pattern de correspondance confirmé:
        excel-app-prod/.../proxy/TYPE/ID → ra.elyse.energy/default/TYPE/ID
        
        Args:
            target_url: URL cible (format excel-app-prod)
            url_analysis: Résultat de l'analyse des patterns
            
        Returns:
            Nom intelligent inféré pour le fichier
        """
        # Extraction des informations de l'URL cible
        url_parts = target_url.rstrip('/').split('/')
        resource_type = url_parts[-2] if len(url_parts) >= 2 else "unknown"
        resource_id = url_parts[-1] if url_parts else "unknown"
        
        # Construction de l'URL ra.elyse.energy correspondante (pattern corrigé)
        ra_url = f"https://ra.elyse.energy/default/{resource_type}/{resource_id}"
        
        # Recherche de correspondance exacte dans les patterns analysés
        ra_patterns = url_analysis.get('ra_patterns', {})
        
        if resource_type in ra_patterns:
            for entry in ra_patterns[resource_type]:
                if entry['id'] == resource_id and entry['sheet_name'] != 'N/A':
                    return entry['sheet_name']
        
        # Fallback: recherche par mots-clés dans les sheet names
        sheet_names_by_type = url_analysis.get('sheet_names_by_type', {})
        
        if resource_type in sheet_names_by_type:
            sheets = sheet_names_by_type[resource_type]
            if sheets:
                # Prendre le premier sheet name du type correspondant
                return sheets[0]
        
        # Fallback: recherche par mots-clés génériques
        all_sheets = []
        for sheets_list in sheet_names_by_type.values():
            all_sheets.extend(sheets_list)
        
        if resource_type in self.resource_type_keywords:
            keywords = self.resource_type_keywords[resource_type]
            for sheet_name in all_sheets:
                sheet_lower = sheet_name.lower()
                if any(keyword in sheet_lower for keyword in keywords):
                    return sheet_name
        
        # Fallback intelligent basé sur le type de ressource
        fallback_mapping = {
            'fiches-techniques': "Fiches_Techniques",
            'utilities': "Utilities",
            'scenarios': "Scenarios_Techniques",
            'process-units': "Equipment_List",
            'matching-matrix': "Dictionnaire"
        }
        
        return fallback_mapping.get(resource_type, resource_type.replace('-', '_').title())
    
    def validate_pattern_correspondence(self, excel_url: str, expected_sheet_name: str, url_analysis: Dict[str, Any]) -> bool:
        """
        Valide qu'une URL excel-app-prod correspond bien au sheet name attendu
        
        Args:
            excel_url: URL excel-app-prod
            expected_sheet_name: Nom de sheet attendu
            url_analysis: Analyse des patterns
            
        Returns:
            True si la correspondance est validée
        """
        inferred_name = self.infer_name_from_url(excel_url, url_analysis)
        return inferred_name.lower() == expected_sheet_name.lower()
