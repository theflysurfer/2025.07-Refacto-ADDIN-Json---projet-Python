import requests
import json
import pandas as pd
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import os

# Configuration du logging
def setup_logging():
    """Configure le système de logging centralisé"""
    log_dir = os.path.join(os.path.dirname(__file__), 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    log_file = os.path.join(log_dir, 'api_transformer.log')
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, mode='w', encoding='utf-8'),  # Mode écrasement
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

class APIDataTransformer:
    """
    Classe pour transformer les données provenant des APIs ELYSE ENERGY
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://excel-app-prod-86675707137.europe-west9.run.app/api/v1/proxy"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'ELYSE-ENERGY-Data-Transformer/1.0',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
        logger.info("APIDataTransformer initialisé")        
    def fetch_matching_matrix(self, matrix_id: int) -> Dict[str, Any]:
        """
        Récupère la matrice de correspondance
        
        Args:
            matrix_id: ID de la matrice
            
        Returns:
            Dict contenant les données de la matrice
        """
        url = f"{self.base_url}/matching-matrix/{matrix_id}"
        params = {"APIKey": self.api_key}
        
        try:
            logger.info(f"Récupération matrice ID: {matrix_id}")
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            logger.info(f"Matrice {matrix_id} récupérée avec succès")
            return data
        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur lors de la récupération de la matrice {matrix_id}: {e}")
            return {}
        except json.JSONDecodeError as e:
            logger.error(f"Erreur décodage JSON matrice {matrix_id}: {e}")
            return {}
    
    def fetch_fiches_techniques(self, fiche_id: int) -> Dict[str, Any]:
        """
        Récupère les fiches techniques
        
        Args:
            fiche_id: ID de la fiche technique
            
        Returns:
            Dict contenant les données de la fiche
        """
        url = f"{self.base_url}/fiches-techniques/{fiche_id}"
        params = {"APIKey": self.api_key}
        
        try:
            logger.info(f"Récupération fiche technique ID: {fiche_id}")
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            logger.info(f"Fiche technique {fiche_id} récupérée avec succès")
            return data
        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur lors de la récupération de la fiche {fiche_id}: {e}")
            return {}
        except json.JSONDecodeError as e:
            logger.error(f"Erreur décodage JSON fiche {fiche_id}: {e}")
            return {}    
    def transform_matrix_data(self, matrix_data: Dict[str, Any]) -> pd.DataFrame:
        """
        Transforme les données de la matrice en DataFrame
        
        Args:
            matrix_data: Données brutes de la matrice
            
        Returns:
            DataFrame avec les données transformées
        """
        if not matrix_data:
            logger.warning("Données matrice vides")
            return pd.DataFrame()
        
        try:
            logger.info("Transformation des données matrice")
            
            # Si les données sont dans une liste
            if isinstance(matrix_data, list):
                df = pd.DataFrame(matrix_data)
            # Si les données sont dans un dictionnaire avec une clé spécifique
            elif isinstance(matrix_data, dict):
                # Chercher la clé contenant les données principales
                data_keys = ['data', 'items', 'results', 'matrix', 'content', 'rows']
                data = None
                
                for key in data_keys:
                    if key in matrix_data:
                        data = matrix_data[key]
                        logger.info(f"Données trouvées sous la clé: {key}")
                        break
                
                if data is None:
                    # Si aucune clé standard n'est trouvée, utiliser directement le dict
                    logger.info("Utilisation directe du dictionnaire comme ligne unique")
                    df = pd.DataFrame([matrix_data])
                else:
                    df = pd.DataFrame(data) if isinstance(data, list) else pd.DataFrame([data])
            else:
                logger.warning("Format de données matrice non reconnu")
                df = pd.DataFrame()
            
            # Nettoyage et normalisation des colonnes
            if not df.empty:
                df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
                logger.info(f"DataFrame matrice créé: {df.shape[0]} lignes, {df.shape[1]} colonnes")
            
            return df
            
        except Exception as e:
            logger.error(f"Erreur lors de la transformation des données matrice: {e}")
            return pd.DataFrame()    
    def transform_fiches_data(self, fiches_data: Dict[str, Any]) -> pd.DataFrame:
        """
        Transforme les données des fiches techniques en DataFrame
        
        Args:
            fiches_data: Données brutes des fiches
            
        Returns:
            DataFrame avec les données transformées
        """
        if not fiches_data:
            logger.warning("Données fiches techniques vides")
            return pd.DataFrame()
        
        try:
            logger.info("Transformation des données fiches techniques")
            
            # Logique similaire à transform_matrix_data
            if isinstance(fiches_data, list):
                df = pd.DataFrame(fiches_data)
            elif isinstance(fiches_data, dict):
                data_keys = ['data', 'items', 'results', 'fiches', 'content', 'rows']
                data = None
                
                for key in data_keys:
                    if key in fiches_data:
                        data = fiches_data[key]
                        logger.info(f"Données fiches trouvées sous la clé: {key}")
                        break
                
                if data is None:
                    logger.info("Utilisation directe du dictionnaire fiches comme ligne unique")
                    df = pd.DataFrame([fiches_data])
                else:
                    df = pd.DataFrame(data) if isinstance(data, list) else pd.DataFrame([data])
            else:
                logger.warning("Format de données fiches non reconnu")
                df = pd.DataFrame()
            
            # Nettoyage et normalisation des colonnes
            if not df.empty:
                df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
                logger.info(f"DataFrame fiches créé: {df.shape[0]} lignes, {df.shape[1]} colonnes")
            
            return df
            
        except Exception as e:
            logger.error(f"Erreur lors de la transformation des données fiches: {e}")
            return pd.DataFrame()    
    def export_to_excel(self, df: pd.DataFrame, filename: str, sheet_name: str = 'Data') -> bool:
        """
        Exporte le DataFrame vers un fichier Excel
        
        Args:
            df: DataFrame à exporter
            filename: Nom du fichier de sortie
            sheet_name: Nom de la feuille Excel
            
        Returns:
            True si succès, False sinon
        """
        try:
            if df.empty:
                logger.warning(f"DataFrame vide, export annulé: {filename}")
                return False
            
            df.to_excel(filename, sheet_name=sheet_name, index=False)
            logger.info(f"Export Excel réussi: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur export Excel {filename}: {e}")
            return False
    
    def export_to_csv(self, df: pd.DataFrame, filename: str) -> bool:
        """
        Exporte le DataFrame vers un fichier CSV
        
        Args:
            df: DataFrame à exporter  
            filename: Nom du fichier de sortie
            
        Returns:
            True si succès, False sinon
        """
        try:
            if df.empty:
                logger.warning(f"DataFrame vide, export annulé: {filename}")
                return False
            
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            logger.info(f"Export CSV réussi: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur export CSV {filename}: {e}")
            return False

def main():
    """
    Fonction principale d'exemple d'utilisation
    """
    # Clé API - À remplacer par votre clé réelle
    API_KEY = "TnJhNXd3b01Rb3IzOTcyaUhzRStrc3ZWcWNiL1RleWhaOHpyRjA1SVNZQjZzR1VFZnAyb3FaeE1EWGVjcHJSYQ=="
    
    try:
        # Initialisation du transformateur
        transformer = APIDataTransformer(API_KEY)
        
        # Récupération des données
        logger.info("Début du traitement des données")
        matrix_data = transformer.fetch_matching_matrix(6)
        fiches_data = transformer.fetch_fiches_techniques(16)
        
        # Transformation en DataFrames
        df_matrix = transformer.transform_matrix_data(matrix_data)
        df_fiches = transformer.transform_fiches_data(fiches_data)
        
        # Affichage des résultats
        if not df_matrix.empty:
            print("\\n=== DONNÉES MATRICE ===")
            print(f"Shape: {df_matrix.shape}")
            print(df_matrix.head())
            
            # Export
            transformer.export_to_excel(df_matrix, 'matrix_data.xlsx', 'Matrix')
            transformer.export_to_csv(df_matrix, 'matrix_data.csv')
        
        if not df_fiches.empty:
            print("\\n=== DONNÉES FICHES TECHNIQUES ===")
            print(f"Shape: {df_fiches.shape}")
            print(df_fiches.head())
            
            # Export
            transformer.export_to_excel(df_fiches, 'fiches_data.xlsx', 'Fiches')
            transformer.export_to_csv(df_fiches, 'fiches_data.csv')
        
        logger.info("Traitement terminé avec succès")
        
    except Exception as e:
        logger.error(f"Erreur dans main(): {e}")
        raise

if __name__ == "__main__":
    main()
