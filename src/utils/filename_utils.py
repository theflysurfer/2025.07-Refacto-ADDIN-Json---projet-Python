"""Utilitaires pour la génération de noms de fichiers intelligents"""
import re
import os
from datetime import datetime
from ..core.config import ProjectConfig

class FileNameGenerator:
    """Générateur de noms de fichiers avec nommage intelligent et sanitisation"""
    
    def __init__(self, config: ProjectConfig):
        self.config = config
    
    def sanitize_filename(self, name: str) -> str:
        """
        Nettoie un nom pour qu'il soit utilisable comme nom de fichier
        
        Args:
            name: Nom à nettoyer
            
        Returns:
            Nom nettoyé et compatible système de fichiers
        """
        # Remplace les caractères non autorisés par des underscores
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', name)
        
        # Remplace les espaces et caractères spéciaux par des underscores
        sanitized = re.sub(r'[\s\-\.\+]+', '_', sanitized)
        
        # Supprime les caractères spéciaux en début/fin
        sanitized = sanitized.strip('._-')
        
        # Gestion des noms vides
        if not sanitized:
            sanitized = "unnamed"
        
        # Limite la longueur
        if len(sanitized) > self.config.max_filename_length:
            sanitized = sanitized[:self.config.max_filename_length]
        
        return sanitized
    
    def generate_timestamped_name(self, base_name: str, timestamp: str = None) -> str:
        """
        Génère un nom de fichier avec timestamp
        
        Args:
            base_name: Nom de base du fichier
            timestamp: Timestamp à utiliser (None = générer maintenant)
            
        Returns:
            Nom de fichier avec timestamp
        """
        clean_name = self.sanitize_filename(base_name)
        
        if timestamp is None:
            timestamp = datetime.now().strftime(self.config.timestamp_format)
        
        return f"{clean_name}_{timestamp}"
    
    def get_full_path(self, filename: str, extension: str = "json") -> str:
        """
        Retourne le chemin complet vers un fichier dans le dossier JSON
        
        Args:
            filename: Nom du fichier (sans extension)
            extension: Extension du fichier
            
        Returns:
            Chemin complet vers le fichier
        """
        if not filename.endswith(f".{extension}"):
            filename = f"{filename}.{extension}"
        
        return os.path.join(self.config.json_dir, filename)
