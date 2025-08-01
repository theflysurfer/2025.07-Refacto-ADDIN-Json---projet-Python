"""Configuration centralisée du projet ELYSE ENERGY avec support .env"""
from dataclasses import dataclass
from typing import Dict, List
import os
from dotenv import load_dotenv

# Charger les variables d'environnement depuis .env
load_dotenv()

@dataclass
class APIConfig:
    """Configuration pour les APIs ELYSE ENERGY"""
    api_key: str
    base_url: str
    timeout: int = 30
    max_retries: int = 3

@dataclass  
class ProjectConfig:
    """Configuration du projet (chemins, formats, etc.)"""
    json_dir: str = "json"
    logs_dir: str = "logs"
    timestamp_format: str = "%Y.%m.%d_%H.%M.%S"
    max_filename_length: int = 50

@dataclass
class MatrixConfig:
    """Configuration spécifique à la matrice de correspondance"""
    expected_entries: int = 2717
    matrix_id: int = 6

def get_config_from_env() -> tuple[APIConfig, ProjectConfig, MatrixConfig]:
    """
    Retourne la configuration chargée depuis les variables d'environnement
    
    Returns:
        Tuple contenant APIConfig, ProjectConfig, MatrixConfig
        
    Raises:
        ValueError: Si des variables d'environnement critiques sont manquantes
    """
    
    # Vérification des variables critiques
    api_key = os.getenv('ELYSE_API_KEY')
    if not api_key:
        raise ValueError("ELYSE_API_KEY manquante dans le fichier .env")
    
    base_url = os.getenv('ELYSE_API_BASE_URL')
    if not base_url:
        raise ValueError("ELYSE_API_BASE_URL manquante dans le fichier .env")
    
    # Configuration API
    api_config = APIConfig(
        api_key=api_key,
        base_url=base_url,
        timeout=int(os.getenv('ELYSE_API_TIMEOUT', '30')),
        max_retries=int(os.getenv('ELYSE_API_MAX_RETRIES', '3'))
    )
    
    # Configuration projet (chemins relatifs au script principal)
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    project_config = ProjectConfig(
        json_dir=os.path.join(base_dir, os.getenv('JSON_OUTPUT_DIR', 'json')),
        logs_dir=os.path.join(base_dir, os.getenv('LOGS_OUTPUT_DIR', 'logs')),
        timestamp_format=os.getenv('TIMESTAMP_FORMAT', '%Y.%m.%d_%H.%M.%S'),
        max_filename_length=int(os.getenv('MAX_FILENAME_LENGTH', '50'))
    )
    
    # Configuration matrice
    matrix_config = MatrixConfig(
        expected_entries=int(os.getenv('EXPECTED_DICTIONARY_ENTRIES', '2717')),
        matrix_id=int(os.getenv('DICTIONARY_MATRIX_ID', '6'))
    )
    
    return api_config, project_config, matrix_config

def get_default_config() -> tuple[APIConfig, ProjectConfig, MatrixConfig]:
    """
    Retourne la configuration par défaut (rétrocompatibilité)
    Utilise maintenant les variables d'environnement
    """
    return get_config_from_env()

def validate_env_file() -> bool:
    """
    Valide que le fichier .env existe et contient les variables nécessaires
    
    Returns:
        True si la configuration est valide, False sinon
    """
    required_vars = [
        'ELYSE_API_KEY',
        'ELYSE_API_BASE_URL'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Variables d'environnement manquantes: {', '.join(missing_vars)}")
        print("📝 Vérifiez votre fichier .env ou copiez .env.example vers .env")
        return False
    
    return True
