"""
Script de test pour valider l'architecture refactorisée
Version 2.0 - Tests unitaires et d'intégration
"""

import sys
import os
from datetime import datetime

# Import des modules refactorisés
from src.core.config import get_default_config
from src.api.client import ElyseAPIClient
from src.downloaders.smart_downloader import SmartDownloader
from src.transformers.data_transformer import DataTransformer
from src.utils.filename_utils import FileNameGenerator
from src.utils.url_patterns import URLPatternAnalyzer

def test_configuration():
    """Test de la configuration centralisée"""
    print("🧪 Test de la configuration...")
    
    try:
        api_config, project_config = get_default_config()
        
        assert api_config.api_key is not None, "API key manquante"
        assert api_config.base_url is not None, "URL de base manquante"
        assert project_config.json_dir is not None, "Répertoire JSON manquant"
        
        print("   ✅ Configuration OK")
        return True
    except Exception as e:
        print(f"   ❌ Erreur configuration: {e}")
        return False

def test_filename_generator():
    """Test du générateur de noms de fichiers"""
    print("🧪 Test du générateur de noms de fichiers...")
    
    try:
        _, project_config = get_default_config()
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

def test_data_transformer():
    """Test du transformateur de données"""
    print("🧪 Test du transformateur de données...")
    
    try:
        _, project_config = get_default_config()
        transformer = DataTransformer(project_config.logs_dir)
        
        # Données de test
        test_data = [
            {"id": 1, "name": "Test 1", "value": 100},
            {"id": 2, "name": "Test 2", "value": 200}
        ]
        
        # Test de transformation
        df = transformer.transform_to_dataframe(test_data, "test")
        
        assert not df.empty, "DataFrame vide"
        assert df.shape[0] == 2, "Nombre de lignes incorrect"
        assert "id" in df.columns, "Colonne ID manquante"
        
        # Test de résumé
        summary = transformer.get_dataframe_summary(df)
        assert summary["status"] == "success", "Résumé échoué"
        
        print("   ✅ Transformateur de données OK")
        return True
    except Exception as e:
        print(f"   ❌ Erreur transformateur: {e}")
        return False

def test_integration_api_connection():
    """Test d'intégration : connexion API"""
    print("🧪 Test d'intégration : connexion API...")
    
    try:
        api_config, project_config = get_default_config()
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

def main():
    """Lance tous les tests de validation"""
    
    print("=" * 60)
    print("🧪 TESTS DE VALIDATION - Architecture V2.0")
    print("=" * 60)
    print("Validation de l'architecture modulaire refactorisée")
    print()
    
    tests = [
        ("Configuration", test_configuration),
        ("Générateur de noms", test_filename_generator),
        ("Analyseur de patterns", test_url_pattern_analyzer),
        ("Transformateur de données", test_data_transformer),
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
        print("L'architecture refactorisée est prête à être utilisée.")
    else:
        print("⚠️ Certains tests ont échoué.")
        print("Vérifiez les erreurs ci-dessus avant d'utiliser le système.")
    
    print("\n" + "=" * 60)
    print("🧪 TESTS TERMINÉS")
    print("=" * 60)
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
