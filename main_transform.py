"""
Point d'entrée principal pour la transformation des données ELYSE ENERGY
Version 2.0 - Architecture modulaire refactorisée
"""

from src.core.config import get_default_config
from src.api.client import ElyseAPIClient
from src.transformers.data_transformer import DataTransformer
import sys
import os

def main():
    """
    Transformation des données API en DataFrames pandas avec export
    
    Workflow:
    1. Récupération des données depuis l'API
    2. Transformation en DataFrames pandas
    3. Export Excel et CSV
    4. Analyse et résumé des données
    """
    
    print("=" * 60)
    print("📊 ELYSE ENERGY - Transformateur de Données V2.0")
    print("=" * 60)
    print("Architecture modulaire refactorisée")
    print("Transformation API → pandas DataFrame")
    print()
    
    try:
        # 1. Configuration
        print("📋 Initialisation de la configuration...")
        api_config, project_config = get_default_config()
        
        # 2. Initialisation des modules
        print("🔧 Initialisation des modules...")
        api_client = ElyseAPIClient(api_config, project_config.logs_dir)
        transformer = DataTransformer(project_config.logs_dir)
        
        # 3. Définition des sources de données
        data_sources = [
            {
                'name': 'Matrice de Correspondance',
                'endpoint': 'matching-matrix/6',
                'type': 'matrix',
                'description': 'Dictionnaire complet des correspondances'
            },
            {
                'name': 'Fiches Techniques',
                'endpoint': 'fiches-techniques/16',
                'type': 'fiches',
                'description': 'Fiches techniques de compression'
            }
        ]
        
        transformed_data = []
        
        # 4. Récupération et transformation des données
        print("\n" + "=" * 60)
        print("🔄 TRANSFORMATION DES DONNÉES")
        print("=" * 60)
        
        for source in data_sources:
            try:
                print(f"\n📥 Traitement: {source['name']}")
                print(f"   Endpoint: {source['endpoint']}")
                print(f"   Description: {source['description']}")
                
                # Récupération des données brutes
                print("   → Récupération des données...")
                raw_data = api_client.get(source['endpoint'])
                
                # Transformation en DataFrame
                print("   → Transformation en DataFrame...")
                df = transformer.transform_to_dataframe(raw_data, source['type'])
                
                if df.empty:
                    print("   ⚠️ DataFrame vide après transformation")
                    continue
                
                # Génération du résumé
                summary = transformer.get_dataframe_summary(df)
                
                # Noms de fichiers pour export
                base_filename = source['name'].lower().replace(' ', '_')
                excel_file = f"{base_filename}_data.xlsx"
                csv_file = f"{base_filename}_data.csv"
                
                # Export Excel
                print("   → Export Excel...")
                excel_success = transformer.export_to_excel(df, excel_file, source['name'])
                
                # Export CSV
                print("   → Export CSV...")
                csv_success = transformer.export_to_csv(df, csv_file)
                
                # Stockage des résultats
                result = {
                    'source': source,
                    'dataframe': df,
                    'summary': summary,
                    'excel_file': excel_file if excel_success else None,
                    'csv_file': csv_file if csv_success else None,
                    'success': True
                }
                
                transformed_data.append(result)
                
                print(f"   ✅ Transformation réussie:")
                print(f"      • Shape: {df.shape[0]} lignes × {df.shape[1]} colonnes")
                print(f"      • Excel: {'✅' if excel_success else '❌'}")
                print(f"      • CSV: {'✅' if csv_success else '❌'}")
                
            except Exception as e:
                print(f"   ❌ Erreur: {e}")
                transformed_data.append({
                    'source': source,
                    'success': False,
                    'error': str(e)
                })
        
        # 5. Analyse détaillée des DataFrames
        print("\n" + "=" * 60)
        print("📈 ANALYSE DÉTAILLÉE DES DONNÉES")
        print("=" * 60)
        
        successful_transformations = [data for data in transformed_data if data['success']]
        
        for data in successful_transformations:
            df = data['dataframe']
            summary = data['summary']
            source_name = data['source']['name']
            
            print(f"\n📊 {source_name}")
            print(f"   Shape: {summary['shape']['rows']} lignes × {summary['shape']['columns']} colonnes")
            
            # Informations sur les colonnes
            if summary['shape']['columns'] <= 10:
                print(f"   Colonnes: {', '.join(summary['columns'])}")
            else:
                print(f"   Premières colonnes: {', '.join(summary['columns'][:5])}...")
            
            # Informations sur les valeurs manquantes
            null_counts = summary['null_counts']
            columns_with_nulls = [col for col, count in null_counts.items() if count > 0]
            
            if columns_with_nulls:
                print(f"   Colonnes avec valeurs manquantes: {len(columns_with_nulls)}")
                for col in columns_with_nulls[:3]:  # Montrer les 3 premières
                    print(f"      • {col}: {null_counts[col]} valeurs manquantes")
                if len(columns_with_nulls) > 3:
                    print(f"      • ... et {len(columns_with_nulls) - 3} autres")
            else:
                print("   ✅ Aucune valeur manquante")
            
            # Mémoire utilisée
            memory_mb = summary['memory_usage'] / (1024 * 1024)
            print(f"   Mémoire: {memory_mb:.2f} MB")
            
            # Aperçu des données
            if summary['sample_data']:
                print("   Aperçu des données:")
                for i, record in enumerate(summary['sample_data'][:2]):
                    sample_keys = list(record.keys())[:3]
                    sample_values = [str(record[key])[:20] + "..." if len(str(record[key])) > 20 else str(record[key]) for key in sample_keys]
                    print(f"      Ligne {i+1}: {dict(zip(sample_keys, sample_values))}")
        
        # 6. Résumé final
        print("\n" + "=" * 60)
        print("🎯 RÉSUMÉ DE LA TRANSFORMATION")
        print("=" * 60)
        
        total_sources = len(data_sources)
        successful_count = len(successful_transformations)
        failed_count = total_sources - successful_count
        
        print(f"📊 Sources traitées: {successful_count}/{total_sources}")
        
        if successful_transformations:
            print("\n✅ Transformations réussies:")
            for data in successful_transformations:
                df = data['dataframe']
                source_name = data['source']['name']
                excel_status = "✅" if data['excel_file'] else "❌"
                csv_status = "✅" if data['csv_file'] else "❌"
                print(f"   • {source_name}: {df.shape[0]}×{df.shape[1]} | Excel: {excel_status} | CSV: {csv_status}")
        
        failed_transformations = [data for data in transformed_data if not data['success']]
        if failed_transformations:
            print("\n❌ Transformations échouées:")
            for data in failed_transformations:
                source_name = data['source']['name']
                error = data['error']
                print(f"   • {source_name}: {error}")
        
        print(f"\n📁 Fichiers exportés dans le répertoire courant")
        print(f"📝 Logs disponibles dans: {project_config.logs_dir}")
        
        print("\n" + "=" * 60)
        print("🎉 TRANSFORMATION V2.0 TERMINÉE")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n💥 ERREUR CRITIQUE: {e}")
        print("Vérifiez les logs pour plus de détails")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
