"""Configuration centralisée du logging"""
import logging
import os
from typing import Optional

def setup_logger(name: str, log_file: str, logs_dir: str) -> logging.Logger:
    """
    Configure un logger centralisé pour un module
    
    Args:
        name: Nom du logger (généralement __name__)
        log_file: Nom du fichier de log
        logs_dir: Répertoire des logs
        
    Returns:
        Logger configuré
    """
    os.makedirs(logs_dir, exist_ok=True)
    log_path = os.path.join(logs_dir, log_file)
    
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # Éviter les handlers multiples lors des imports répétés
    if not logger.handlers:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Handler fichier (mode écrasement pour suivre les best practices)
        file_handler = logging.FileHandler(log_path, mode='w', encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        # Handler console pour feedback immédiat
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    return logger

def get_module_logger(module_name: str, logs_dir: str) -> logging.Logger:
    """
    Raccourci pour obtenir un logger de module avec nommage automatique
    
    Args:
        module_name: Nom du module (__name__)
        logs_dir: Répertoire des logs
        
    Returns:
        Logger configuré
    """
    log_filename = f"{module_name.split('.')[-1]}.log"
    return setup_logger(module_name, log_filename, logs_dir)
