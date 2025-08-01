"""
Point d'entrée principal pour le téléchargement intelligent des données ELYSE ENERGY
Version 2.0 - Architecture modulaire refactorisée
"""

from src.core.config import get_default_config
from src.downloaders.smart_downloader import SmartDownloader
from src.utils.url_patterns import URLPatternAnalyzer
import sys
import os

def main():
    """
    Téléchargement intelligent complet avec l'architecture refactorisée
    
    Workflow:
    1. Téléchargement du dictionnaire complet (2717 entrées)
    2. Analyse des patterns d'URLs pour correspondance intelligente
    3. Téléchargement des ressources avec nommage automatique
    """
    
    print("=" * 60)
    print("🚀 ELYSE ENERGY - Téléchargeur Intelligent V2.0")
    print("=" * 60)
    print("Architecture modulaire refactorisée")
    print("Corrections des bugs critiques appliquées")
    print()
    
    try:
        # 1. Configuration
        print("📋 Initialisation de la configuration...")
        api_config, project_config = get_default_config()
        
        # 2. Initialisation des modules
        print("🔧 Initialisation des modules...")
        downloader = SmartDownloader(api_config, project_config)
        analyzer = URLPatternAnalyzer()
        
        # 3. Téléchargement du dictionnaire complet
        print("\n" + "=" * 60)
        print("📚 PHASE 1: Téléchargement du dictionnaire complet")
        print("=" * 60)
        
        print("Récupération de la matrice de correspondance (ID: 6)...")
        print("Validation: exactement 2717 entrées attendues")
        
        dictionary = downloader.download_complete_dictionary(6, expected_count=2717)
        
        if len(dictionary) == 2717:
            print("✅ SUCCÈS: Dictionnaire complet récupéré (2717 entrées)")
        else:
            print(f"⚠️ ATTENTION: {len(dictionary)} entrées récupérées au lieu de 2717")
        
        # 4. Analyse des patterns d'URLs
        print("\n" + "=" * 60)
        print("🔍 PHASE 2: Analyse des patterns d'URLs")
        print("=" * 60)
        
        print("Analyse de la correspondance excel-app-prod ↔ ra.elyse.energy...")
        url_analysis = analyzer.analyze_patterns(dictionary)
        
        print(f"📊 Résultats de l'analyse:")
        print(f"   • URLs ra.elyse.energy: {url_analysis['summary']['ra_urls_count']}")
        print(f"   • Types de ressources: {len(url_analysis['summary']['resource_types_found'])}")
        print(f"   • Sheet names uniques: {url_analysis['summary']['total_unique_sheets']}")
        
        # 5. Téléchargement des ressources avec nommage intelligent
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
                
                # Analyse de la structure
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
        
        # 6. Résumé final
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
        print("🎉 TÉLÉCHARGEMENT INTELLIGENT V2.0 TERMINÉ")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n💥 ERREUR CRITIQUE: {e}")
        print("Vérifiez les logs pour plus de détails")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
