"""Configuration centralisée du projet ELYSE ENERGY"""
from dataclasses import dataclass
from typing import Dict, List
import os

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

def get_default_config() -> tuple[APIConfig, ProjectConfig]:
    """Retourne la configuration par défaut du projet"""
    
    # Configuration API ELYSE ENERGY
    api_config = APIConfig(
        api_key="TnJhNXd3b01Rb3IzOTcyaUhzRStrc3ZWcWNiL1RleWhaOHpyRjA1SVNZQjZzR1VFZnAyb3FaeE1EWGVjcHJSYQ==",
        base_url="https://excel-app-prod-86675707137.europe-west9.run.app/api/v1/proxy"
    )
    
    # Configuration projet (chemins relatifs au script principal)
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    project_config = ProjectConfig(
        json_dir=os.path.join(base_dir, "json"),
        logs_dir=os.path.join(base_dir, "logs")
    )
    
    return api_config, project_config
