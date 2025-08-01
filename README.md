# ELYSE ENERGY - Téléchargeur JSON Intelligent V2.0

## 🚀 Architecture Modulaire Refactorisée

Version 2.0 du téléchargeur intelligent avec architecture modulaire, séparation des responsabilités et correction des bugs critiques.

## 📋 Nouveautés de la V2.0

### ✅ Architecture Modulaire
- **Séparation des responsabilités** : chaque module a un rôle précis
- **Code réutilisable** : client API, transformateur, utilitaires
- **Testabilité améliorée** : tests unitaires possibles
- **Maintenance facilitée** : structure claire et organisée

### ✅ Corrections des Bugs Critiques
- **Bug pagination résolu** : récupération exacte des 2717 entrées du dictionnaire
- **Pattern URL corrigé** : correspondance exacte excel-app-prod ↔ ra.elyse.energy
- **Nommage intelligent précis** : plus d'approximations

### ✅ Fonctionnalités Avancées
- **Logging centralisé** par module
- **Configuration externalisée**
- **Gestion d'erreurs robuste**
- **Validation automatique des données**

## 🏗️ Structure du Projet

```
📁 src/                          # Code source modulaire
├── 📁 core/                     # Configuration et logging
│   ├── config.py               # Configuration centralisée
│   └── logging_setup.py        # Setup logging par module
├── 📁 api/                      # Client API réutilisable
│   └── client.py               # ElyseAPIClient avec pagination
├── 📁 downloaders/              # Téléchargeurs intelligents
│   └── smart_downloader.py     # SmartDownloader V2
├── 📁 transformers/             # Transformation de données
│   └── data_transformer.py     # DataTransformer pour pandas
└── 📁 utils/                    # Utilitaires réutilisables
    ├── filename_utils.py        # Génération noms de fichiers
    └── url_patterns.py          # Analyse patterns URLs

📄 main_download.py              # Point d'entrée téléchargement
📄 main_transform.py             # Point d'entrée transformation
📄 test_architecture.py          # Tests de validation

📁 json/                         # Fichiers JSON téléchargés
📁 logs/                         # Logs centralisés par module
```

## 🚀 Utilisation

### Installation
```bash
# Activation de l'environnement virtuel
venv\Scripts\activate

# Installation des dépendances (si nécessaire)
pip install -r requirements.txt
```

### Téléchargement Intelligent
```bash
# Téléchargement complet avec nommage intelligent
python main_download.py
```

**Fonctionnalités:**
- Récupération du dictionnaire complet (2717 entrées exactes)
- Analyse des patterns d'URLs pour correspondance intelligente
- Téléchargement automatique des ressources avec nommage intelligent
- Validation des données et logging détaillé

### Transformation des Données
```bash
# Transformation API → pandas DataFrame
python main_transform.py
```

**Fonctionnalités:**
- Transformation automatique JSON → pandas DataFrame
- Export Excel et CSV
- Analyse détaillée des données
- Résumés statistiques automatiques

### Tests de Validation
```bash
# Validation de l'architecture refactorisée
python test_architecture.py
```

## 📊 APIs Supportées

### Dictionnaire de Correspondance
- **Endpoint**: `matching-matrix/6`
- **Données**: 2717 entrées exactes
- **Format**: Dictionnaire avec correspondances URL ↔ SheetName

### Ressources Techniques
- **Fiches Techniques**: `fiches-techniques/16` → Compression
- **Utilitaires**: `utilities/10` → Water_Treatment  
- **Scénarios**: `scenarios/5` → Scenarios_Techniques
- **Unités de Processus**: `process-units/12` → Equipment_List

## 🔧 Configuration

### Configuration API
```python
# src/core/config.py
api_config = APIConfig(
    api_key="TnJhNXd3b01Rb3IzOTcyaUhzRStrc3ZWcWNiL1RleWhaOHpyRjA1SVNZQjZzR1VFZnAyb3FaeE1EWGVjcHJSYQ==",
    base_url="https://excel-app-prod-86675707137.europe-west9.run.app/api/v1/proxy",
    timeout=30
)
```

### Configuration Projet
```python
project_config = ProjectConfig(
    json_dir="json",
    logs_dir="logs",
    timestamp_format="%Y.%m.%d_%H.%M.%S"
)
```

## 📝 Exemples d'Usage

### Usage Programmatique - Téléchargement
```python
from src.core.config import get_default_config
from src.downloaders.smart_downloader import SmartDownloader
from src.utils.url_patterns import URLPatternAnalyzer

# Configuration
api_config, project_config = get_default_config()

# Initialisation
downloader = SmartDownloader(api_config, project_config)
analyzer = URLPatternAnalyzer()

# Téléchargement du dictionnaire
dictionary = downloader.download_complete_dictionary(6)

# Analyse des patterns
url_analysis = analyzer.analyze_patterns(dictionary)

# Téléchargement d'une ressource avec nommage intelligent
resource_data = downloader.download_resource_with_smart_naming(
    'fiches-techniques', 16, url_analysis
)
```

### Usage Programmatique - Transformation
```python
from src.core.config import get_default_config
from src.api.client import ElyseAPIClient
from src.transformers.data_transformer import DataTransformer

# Configuration
api_config, project_config = get_default_config()

# Récupération des données
client = ElyseAPIClient(api_config, project_config.logs_dir)
raw_data = client.get('matching-matrix/6')

# Transformation en DataFrame
transformer = DataTransformer(project_config.logs_dir)
df = transformer.transform_to_dataframe(raw_data, 'matrix')

# Export
transformer.export_to_excel(df, 'matrix_data.xlsx')
transformer.export_to_csv(df, 'matrix_data.csv')
```

## 🐛 Corrections des Bugs Critiques

### Bug 1: Récupération Incomplète (RÉSOLU ✅)
- **Problème**: Seulement 1000/2717 entrées récupérées
- **Cause**: Pagination défaillante avec clés dupliquées
- **Solution**: Récupération directe avec `limit=3000` + fallback pagination améliorée

### Bug 2: Pattern URL Incorrect (RÉSOLU ✅)
- **Problème**: Pattern `excel-app-prod → ra.elyse.energy/default/elyse/X` incorrect
- **Solution**: Pattern corrigé `excel-app-prod/.../proxy/TYPE/ID → ra.elyse.energy/default/TYPE/ID`

## 📊 Architecture Modulaire Finale

L'architecture V2.0 transforme un code monolithique en système modulaire professionnel avec séparation claire des responsabilités.

## 📈 Logs et Monitoring

### Logs Structurés par Module
- `logs/client.log` : Requêtes API et réponses
- `logs/smart_downloader.log` : Téléchargements et nommage
- `logs/data_transformer.log` : Transformations pandas
- `logs/filename_utils.log` : Génération de noms de fichiers
- `logs/url_patterns.log` : Analyse des patterns

### Monitoring Automatique
- Validation du nombre d'entrées (2717 attendues)
- Vérification de la correspondance des patterns URL
- Suivi des performances et erreurs
- Rapports de téléchargement détaillés

## ⚡ Performance

### Optimisations V2.0
- **Récupération directe** : Moins d'appels API avec `limit=3000`
- **Session HTTP réutilisable** : Pool de connexions
- **Logs centralisés** : Mode écrasement pour éviter l'accumulation
- **Validation précoce** : Arrêt rapide en cas d'erreur

### Métriques Typiques
- **Dictionnaire complet** : ~30 secondes (2717 entrées)
- **Ressource individuelle** : ~5 secondes
- **Transformation pandas** : <1 seconde pour 1000 lignes
- **Export Excel/CSV** : <2 secondes

## 🎯 Architecture Pure V2.0

### Scripts Principaux
- `main_download.py` → Téléchargement intelligent complet
- `main_transform.py` → Transformation API vers pandas
- `test_architecture.py` → Validation de l'architecture

### Formats de Sortie
- **JSON** : Données brutes avec nommage intelligent
- **Excel** : DataFrames exportés avec structure préservée
- **CSV** : Données tabulaires avec encodage UTF-8

## 🔍 Tests et Validation

### Tests Automatisés
```bash
python test_architecture.py
```

**Tests couverts:**
- Configuration centralisée
- Générateur de noms de fichiers
- Analyseur de patterns d'URLs
- Transformateur de données
- Intégration API (connexion)

### Validation Manuelle
- Vérification du nombre exact d'entrées (2717)
- Test des correspondances URL
- Validation des exports Excel/CSV
- Contrôle de la qualité des logs

## 🛠️ Développement

### Ajout de Nouvelles Ressources
```python
# Dans main_download.py, ajouter à resources_to_download:
('nouveau-type', id_ressource, 'Description'),
```

### Extension du Transformateur
```python
# Hériter de DataTransformer pour logique spécifique
class CustomTransformer(DataTransformer):
    def custom_transform(self, data):
        # Logique personnalisée
        pass
```

## 📞 Support

### Debugging
1. Vérifier les logs dans `logs/`
2. Lancer `test_architecture.py`
3. Valider la configuration dans `src/core/config.py`

### Problèmes Courants
- **Erreur 2717 entrées** : Vérifier la connexion API et la pagination
- **Patterns URL** : Contrôler `URLPatternAnalyzer.infer_name_from_url()`
- **Export échoué** : Vérifier les permissions fichiers

---

## 🎉 Conclusion

L'architecture V2.0 transforme le projet monolithique en système modulaire robuste, corrige les bugs critiques et améliore significativement la maintenabilité et les performances.

**Prêt pour la production** avec validation complète des 2717 entrées et correspondances URL exactes.
