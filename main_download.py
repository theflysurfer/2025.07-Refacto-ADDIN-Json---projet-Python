"""
Point d'entrée principal pour le téléchargement intelligent des données ELYSE ENERGY
Version 2.1 - Architecture épurée avec configuration .env
"""

from src.core.config import get_config_from_env, validate_env_file
from src.downloaders.smart_downloader import SmartDownloader
from src.utils.url_patterns import URLPatternAnalyzer
import sys
import os

def main():
    """
    Téléchargement intelligent complet avec l'architecture épurée V2.1
    
    Workflow:
    1. Validation configuration .env
    2. Téléchargement du dictionnaire complet (configuré via .env)
    3. Analyse des patterns d'URLs pour correspondance intelligente
    4. Téléchargement des ressources avec nommage automatique
    """
    
    print("=" * 60)
    print("🚀 ELYSE ENERGY - Téléchargeur JSON Intelligent V2.1")
    print("=" * 60)
    print("Architecture épurée - Configuration .env")
    print("Focus: Téléchargement JSON pur (sans pandas/Excel)")
    print()
    
    try:
        # 1. Validation de la configuration .env
        print("📋 Validation de la configuration .env...")
        if not validate_env_file():
            print("❌ Configuration invalide. Arrêt du programme.")
            return False
        
        print("✅ Configuration .env validée")
        
        # 2. Chargement de la configuration
        print("🔧 Chargement de la configuration...")
        api_config, project_config, matrix_config = get_config_from_env()
        
        print(f"   • API Base URL: {api_config.base_url}")
        print(f"   • Dossier JSON: {project_config.json_dir}")
        print(f"   • Entrées attendues: {matrix_config.expected_entries}")
        
        # 3. Initialisation des modules
        print("\n🔧 Initialisation des modules...")
        downloader = SmartDownloader(api_config, project_config, matrix_config)
        analyzer = URLPatternAnalyzer()
        
        # 4. Téléchargement du dictionnaire complet
        print("\n" + "=" * 60)
        print("📚 PHASE 1: Téléchargement du dictionnaire complet")
        print("=" * 60)
        
        print(f"Récupération de la matrice de correspondance (ID: {matrix_config.matrix_id})...")
        print(f"Validation: exactement {matrix_config.expected_entries} entrées attendues")
        
        dictionary = downloader.download_complete_dictionary()
        
        if len(dictionary) == matrix_config.expected_entries:
            print(f"✅ SUCCÈS: Dictionnaire complet récupéré ({matrix_config.expected_entries} entrées)")
        else:
            print(f"⚠️ ATTENTION: {len(dictionary)} entrées récupérées au lieu de {matrix_config.expected_entries}")
        
        # 5. Analyse des patterns d'URLs
        print("\n" + "=" * 60)
        print("🔍 PHASE 2: Analyse des patterns d'URLs")
        print("=" * 60)
        
        print("Analyse de la correspondance excel-app-prod ↔ ra.elyse.energy...")
        url_analysis = analyzer.analyze_patterns(dictionary)
        
        print(f"📊 Résultats de l'analyse:")
        print(f"   • URLs ra.elyse.energy: {url_analysis['summary']['ra_urls_count']}")
        print(f"   • Types de ressources: {len(url_analysis['summary']['resource_types_found'])}")
        print(f"   • Sheet names uniques: {url_analysis['summary']['total_unique_sheets']}")
        
        # 6. Téléchargement des ressources avec nommage intelligent
        print("\n" + "=" * 60)
        print("📥 PHASE 3: Téléchargement des ressources")
        print("=" * 60)
        
        # Définition des ressources à télécharger
        resources_to_download = [
            ('fiches-techniques', 16, 'Fiches techniques de compression'),
            ('utilities', 10, 'Utilitaires et traitement eau'),
            ('scenarios', 5, 'Scénarios techniques'),
            ('process-units', 12, 'Unités de processus')
        ]
        
        downloaded_resources = []
        
        for resource_type, resource_id, description in resources_to_download:
            try:
                print(f"\n📄 Téléchargement: {description}")
                print(f"   Type: {resource_type}, ID: {resource_id}")
                
                resource_data = downloader.download_resource_with_smart_naming(
                    resource_type, resource_id, url_analysis
                )
                
                # Analyse de la structure (JSON pur)
                structure_info = downloader.analyze_json_structure(resource_data, resource_type)
                
                downloaded_resources.append({
                    'type': resource_type,
                    'id': resource_id,
                    'description': description,
                    'size': structure_info['size'],
                    'success': True
                })
                
                print(f"   ✅ Téléchargé avec succès")
                
            except Exception as e:
                print(f"   ❌ Erreur: {e}")
                downloaded_resources.append({
                    'type': resource_type,
                    'id': resource_id,
                    'description': description,
                    'success': False,
                    'error': str(e)
                })
        
        # 7. Résumé final
        print("\n" + "=" * 60)
        print("🎯 RÉSUMÉ DU TÉLÉCHARGEMENT")
        print("=" * 60)
        
        print(f"📚 Dictionnaire: {len(dictionary)} entrées")
        
        successful_downloads = [r for r in downloaded_resources if r['success']]
        failed_downloads = [r for r in downloaded_resources if not r['success']]
        
        print(f"📥 Ressources téléchargées: {len(successful_downloads)}/{len(resources_to_download)}")
        
        if successful_downloads:
            print("\n✅ Téléchargements réussis:")
            for resource in successful_downloads:
                print(f"   • {resource['description']} ({resource['size']} éléments)")
        
        if failed_downloads:
            print("\n❌ Téléchargements échoués:")
            for resource in failed_downloads:
                print(f"   • {resource['description']}: {resource['error']}")
        
        print(f"\n📁 Fichiers sauvegardés dans: {project_config.json_dir}")
        print(f"📝 Logs disponibles dans: {project_config.logs_dir}")
        print(f"⏱️ Session timestamp: {downloader.timestamp}")
        
        print("\n" + "=" * 60)
        print("🎉 TÉLÉCHARGEMENT INTELLIGENT V2.1 TERMINÉ")
        print("=" * 60)
        print("✨ Architecture épurée - JSON pur - Configuration .env")
        
        return True
        
    except Exception as e:
        print(f"\n💥 ERREUR CRITIQUE: {e}")
        if "ELYSE_API_KEY" in str(e) or ".env" in str(e):
            print("📝 Vérifiez votre fichier .env (copiez .env.example si nécessaire)")
        print("Vérifiez les logs pour plus de détails")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
