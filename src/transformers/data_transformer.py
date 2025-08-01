"""Transformateur de données API vers pandas DataFrame - Version refactorisée"""
import pandas as pd
import json
from typing import Dict, Any, List, Optional
from ..core.logging_setup import get_module_logger

class DataTransformer:
    """
    Transformateur de données JSON en DataFrames pandas structurés
    
    Version refactorisée avec logique unifiée et gestion d'erreurs améliorée
    """
    
    def __init__(self, logs_dir: str):
        """
        Initialise le transformateur de données
        
        Args:
            logs_dir: Répertoire pour les logs
        """
        self.logger = get_module_logger(__name__, logs_dir)
        
        # Clés communes pour identifier les données tabulaires dans les JSONs
        self.data_keys = ['data', 'items', 'results', 'matrix', 'content', 'rows', 'records']
        
        self.logger.info("DataTransformer initialisé")
    
    def transform_to_dataframe(self, data: Dict[str, Any], data_type: str = "generic") -> pd.DataFrame:
        """
        Transforme les données JSON en DataFrame avec logique unifiée
        
        Args:
            data: Données JSON à transformer
            data_type: Type de données pour le logging (ex: "matrix", "fiches")
            
        Returns:
            DataFrame pandas avec les données transformées
        """
        if not data:
            self.logger.warning(f"Données {data_type} vides")
            return pd.DataFrame()
        
        try:
            self.logger.info(f"Transformation des données {data_type}")
            
            # Extraction du DataFrame depuis la structure JSON
            df = self._extract_dataframe_from_json(data)
            
            if not df.empty:
                # Normalisation des colonnes
                df = self._normalize_columns(df)
                self.logger.info(f"DataFrame {data_type} créé: {df.shape[0]} lignes, {df.shape[1]} colonnes")
                
                # Log des colonnes principales
                if df.shape[1] <= 10:
                    self.logger.info(f"Colonnes: {list(df.columns)}")
                else:
                    self.logger.info(f"Premières colonnes: {list(df.columns[:10])}...")
            else:
                self.logger.warning(f"DataFrame {data_type} vide après transformation")
            
            return df
            
        except Exception as e:
            self.logger.error(f"Erreur transformation {data_type}: {e}")
            return pd.DataFrame()
    
    def _extract_dataframe_from_json(self, data: Dict[str, Any]) -> pd.DataFrame:
        """
        Extrait un DataFrame depuis différentes structures JSON possibles
        
        Args:
            data: Données JSON
            
        Returns:
            DataFrame extrait ou vide si échec
        """
        # Cas 1: Les données sont déjà une liste
        if isinstance(data, list):
            self.logger.info("Données au format liste directe")
            return pd.DataFrame(data)
        
        # Cas 2: Les données sont dans un dictionnaire
        if isinstance(data, dict):
            # Recherche dans les clés communes
            for key in self.data_keys:
                if key in data:
                    nested_data = data[key]
                    self.logger.info(f"Données trouvées sous la clé: {key}")
                    
                    if isinstance(nested_data, list):
                        return pd.DataFrame(nested_data)
                    elif isinstance(nested_data, dict):
                        return pd.DataFrame([nested_data])
            
            # Cas spécial: dictionnaire avec des clés numériques (style API ELYSE)
            # Exemple: {"1": {...}, "2": {...}, ...}
            if self._is_numeric_keyed_dict(data):
                self.logger.info("Dictionnaire avec clés numériques détecté")
                records = []
                for key, value in data.items():
                    if isinstance(value, dict):
                        # Ajouter l'ID comme colonne
                        record = value.copy()
                        record['id'] = key
                        records.append(record)
                    else:
                        records.append({'id': key, 'value': value})
                return pd.DataFrame(records)
            
            # Fallback: utiliser le dictionnaire directement comme une ligne
            self.logger.info("Utilisation du dictionnaire comme ligne unique")
            return pd.DataFrame([data])
        
        # Cas 3: Autres types de données
        self.logger.warning(f"Type de données non supporté: {type(data)}")
        return pd.DataFrame()
    
    def _is_numeric_keyed_dict(self, data: dict) -> bool:
        """
        Vérifie si un dictionnaire a des clés numériques (indique une structure record-like)
        
        Args:
            data: Dictionnaire à vérifier
            
        Returns:
            True si les clés sont majoritairement numériques
        """
        if not data:
            return False
        
        numeric_keys = 0
        total_keys = len(data)
        
        for key in list(data.keys())[:10]:  # Test sur les 10 premières clés
            try:
                int(key)
                numeric_keys += 1
            except (ValueError, TypeError):
                pass
        
        # Si plus de 80% des clés sont numériques
        return (numeric_keys / min(10, total_keys)) > 0.8
    
    def _normalize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normalise les noms de colonnes selon les standards du projet
        
        Args:
            df: DataFrame à normaliser
            
        Returns:
            DataFrame avec colonnes normalisées
        """
        original_columns = list(df.columns)
        
        # Normalisation : minuscules, espaces -> underscores, trim
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')
        
        # Log des changements si nécessaire
        new_columns = list(df.columns)
        if original_columns != new_columns:
            self.logger.info("Colonnes normalisées")
            
        return df
    
    def export_to_excel(self, df: pd.DataFrame, filename: str, sheet_name: str = 'Data') -> bool:
        """
        Exporte le DataFrame vers un fichier Excel avec gestion d'erreurs
        
        Args:
            df: DataFrame à exporter
            filename: Nom du fichier de sortie
            sheet_name: Nom de la feuille Excel
            
        Returns:
            True si succès, False sinon
        """
        try:
            if df.empty:
                self.logger.warning(f"DataFrame vide, export Excel annulé: {filename}")
                return False
            
            df.to_excel(filename, sheet_name=sheet_name, index=False)
            self.logger.info(f"Export Excel réussi: {filename} ({df.shape[0]} lignes)")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur export Excel {filename}: {e}")
            return False
    
    def export_to_csv(self, df: pd.DataFrame, filename: str) -> bool:
        """
        Exporte le DataFrame vers un fichier CSV avec gestion d'erreurs
        
        Args:
            df: DataFrame à exporter
            filename: Nom du fichier de sortie
            
        Returns:
            True si succès, False sinon
        """
        try:
            if df.empty:
                self.logger.warning(f"DataFrame vide, export CSV annulé: {filename}")
                return False
            
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            self.logger.info(f"Export CSV réussi: {filename} ({df.shape[0]} lignes)")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur export CSV {filename}: {e}")
            return False
    
    def get_dataframe_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Génère un résumé détaillé du DataFrame
        
        Args:
            df: DataFrame à analyser
            
        Returns:
            Dictionnaire avec les informations de résumé
        """
        if df.empty:
            return {'status': 'empty', 'message': 'DataFrame vide'}
        
        summary = {
            'status': 'success',
            'shape': {'rows': df.shape[0], 'columns': df.shape[1]},
            'columns': list(df.columns),
            'dtypes': df.dtypes.to_dict(),
            'memory_usage': df.memory_usage(deep=True).sum(),
            'null_counts': df.isnull().sum().to_dict(),
            'sample_data': df.head(3).to_dict('records') if len(df) > 0 else []
        }
        
        # Informations supplémentaires pour les colonnes numériques
        numeric_columns = df.select_dtypes(include=['number']).columns
        if len(numeric_columns) > 0:
            summary['numeric_summary'] = df[numeric_columns].describe().to_dict()
        
        return summary
