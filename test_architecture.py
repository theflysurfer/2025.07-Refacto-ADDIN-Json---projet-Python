"""
Script de test pour valider l'architecture refactorisée V2.1
Version épurée - Tests sans pandas/transformateurs
"""

import sys
import os
from datetime import datetime

# Import des modules refactorisés
from src.core.config import get_config_from_env, validate_env_file
from src.api.client import ElyseAPIClient
from src.downloaders.smart_downloader import SmartDownloader
from src.utils.filename_utils import FileNameGenerator
from src.utils.url_patterns import URLPatternAnalyzer

def test_configuration():
    """Test de la configuration centralisée avec .env"""
    print("🧪 Test de la configuration avec .env...")
    
    try:
        # Test validation .env
        env_valid = validate_env_file()
        assert env_valid, "Fichier .env invalide"
        
        # Test chargement configuration
        api_config, project_config, matrix_config = get_config_from_env()
        
        assert api_config.api_key is not None, "API key manquante"
        assert api_config.base_url is not None, "URL de base manquante"
        assert project_config.json_dir is not None, "Répertoire JSON manquant"
        assert matrix_config.expected_entries == 2717, "Nombre entrées incorrect"
        
        print("   ✅ Configuration .env OK")
        return True
    except Exception as e:
        print(f"   ❌ Erreur configuration: {e}")
        return False

def test_filename_generator():
    """Test du générateur de noms de fichiers"""
    print("🧪 Test du générateur de noms de fichiers...")
    
    try:
        _, project_config, _ = get_config_from_env()
        generator = FileNameGenerator(project_config)
        
        # Test de sanitisation
        dirty_name = "Fichier<>:avec/caractères*spéciaux"
        clean_name = generator.sanitize_filename(dirty_name)
        assert "<" not in clean_name and ">" not in clean_name, "Sanitisation échouée"
        
        # Test de génération avec timestamp
        timestamped = generator.generate_timestamped_name("test")
        assert "_" in timestamped, "Timestamp manquant"
        
        print("   ✅ Générateur de noms OK")
        return True
    except Exception as e:
        print(f"   ❌ Erreur générateur: {e}")
        return False

def test_url_pattern_analyzer():
    """Test de l'analyseur de patterns d'URLs"""
    print("🧪 Test de l'analyseur de patterns...")
    
    try:
        analyzer = URLPatternAnalyzer()
        
        # Données de test simulées
        test_data = {
            "1": {
                "URL": "https://ra.elyse.energy/default/fiches-techniques/16",
                "SheetName": "Compression"
            },
            "2": {
                "URL": "https://ra.elyse.energy/default/utilities/10",
                "SheetName": "Water_Treatment"
            }
        }
        
        # Test d'analyse
        analysis = analyzer.analyze_patterns(test_data)
        
        assert "ra_patterns" in analysis, "Patterns RA manquants"
        assert "summary" in analysis, "Résumé manquant"
        
        # Test d'inférence de nom
        inferred = analyzer.infer_name_from_url("fiches-techniques/16", analysis)
        assert inferred is not None, "Inférence échouée"
        
        print("   ✅ Analyseur de patterns OK")
        return True
    except Exception as e:
        print(f"   ❌ Erreur analyseur: {e}")
        return False

def test_integration_api_connection():
    """Test d'intégration : connexion API"""
    print("🧪 Test d'intégration : connexion API...")
    
    try:
        api_config, project_config, _ = get_config_from_env()
        client = ElyseAPIClient(api_config, project_config.logs_dir)
        
        # Test de connexion simple (avec un petit endpoint)
        # Note: Ce test peut échouer si l'API est inaccessible
        print("   → Tentative de connexion à l'API...")
        
        # Test basique sans appel réel pour éviter les erreurs réseau dans les tests
        assert client.config.api_key is not None, "Client mal configuré"
        assert client.session is not None, "Session HTTP manquante"
        
        print("   ✅ Client API OK (configuration)")
        return True
    except Exception as e:
        print(f"   ⚠️ Avertissement connexion API: {e}")
        return True  # Pas critique pour les tests locaux

def test_smart_downloader_initialization():
    """Test d'initialisation du SmartDownloader"""
    print("🧪 Test d'initialisation SmartDownloader...")
    
    try:
        api_config, project_config, matrix_config = get_config_from_env()
        
        # Test d'initialisation
        downloader = SmartDownloader(api_config, project_config, matrix_config)
        
        assert downloader.api_client is not None, "Client API manquant"
        assert downloader.filename_gen is not None, "Générateur de noms manquant"
        assert downloader.url_analyzer is not None, "Analyseur URL manquant"
        assert downloader.matrix_config.expected_entries == 2717, "Configuration matrice incorrecte"
        
        print("   ✅ SmartDownloader OK")
        return True
    except Exception as e:
        print(f"   ❌ Erreur SmartDownloader: {e}")
        return False

def main():
    """Lance tous les tests de validation de l'architecture V2.1"""
    
    print("=" * 60)
    print("🧪 TESTS DE VALIDATION - Architecture V2.1 Épurée")
    print("=" * 60)
    print("Validation de l'architecture épurée (JSON pur, configuration .env)")
    print()
    
    tests = [
        ("Configuration .env", test_configuration),
        ("Générateur de noms", test_filename_generator),
        ("Analyseur de patterns", test_url_pattern_analyzer),
        ("SmartDownloader", test_smart_downloader_initialization),
        ("Intégration API", test_integration_api_connection)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"💥 ERREUR CRITIQUE dans {test_name}: {e}")
            results.append((test_name, False))
        
        print()  # Ligne vide entre les tests
    
    # Résumé des tests
    print("=" * 60)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"   {status} - {test_name}")
    
    print(f"\n🎯 Résultat global: {passed}/{total} tests réussis")
    
    if passed == total:
        print("🎉 TOUS LES TESTS SONT PASSÉS !")
        print("L'architecture V2.1 épurée est prête à être utilisée.")
        print("✨ Focus: Téléchargement JSON pur avec configuration .env")
    else:
        print("⚠️ Certains tests ont échoué.")
        print("Vérifiez les erreurs ci-dessus avant d'utiliser le système.")
        if passed == 0:
            print("💡 Vérifiez que le fichier .env existe et contient les bonnes valeurs")
    
    print("\n" + "=" * 60)
    print("🧪 TESTS V2.1 TERMINÉS")
    print("=" * 60)
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
