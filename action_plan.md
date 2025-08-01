# Plan d'Action - Refactorisation ADDIN JSON vers Python

## 🎯 MISSION DU PROJET
Remplacer un ADDIN VBA Excel existant par une solution Python moderne pour traiter des données provenant d'APIs ELYSE ENERGY et les transformer en formats exploitables (Excel/CSV).

## 📍 CONTEXTE TECHNIQUE COMPLET

### APIs Cibles
- **URL DICT (Dictionnaire)**: `https://excel-app-prod-86675707137.europe-west9.run.app/api/v1/proxy/matching-matrix/6?APIKey=TnJhNXd3b01Rb3IzOTcyaUhzRStrc3ZWcWNiL1RleWhaOHpyRjA1SVNZQjZzR1VFZnAyb3FaeE1EWGVjcHJSYQ==`
- **URL DATA (Fiche Compression)**: `https://excel-app-prod-86675707137.europe-west9.run.app/api/v1/proxy/fiches-techniques/16?APIKey=TnJhNXd3b01Rb3IzOTcyaUhzRStrc3ZWcWNiL1RleWhaOHpyRjA1SVNZQjZzR1VFZnAyb3FaeE1EWGVjcHJSYQ==`

### Chemin Projet
```
C:\Users\JulienFernandez\ELYSE ENERGY\EL'IT - Documents\04.VBA addin\2025.07 Refacto ADDIN Json - projet Python
```

### Technologies Stack
- **Python 3.8+** avec environnement virtuel obligatoire
- **Bibliothèques** : requests, pandas, openpyxl, pytest
- **Format commandes** : PowerShell avec préfixe "chcp 65001"
- **Structure logs** : /logs avec écrasement, pas d'historique

## 📊 ÉTAT ACTUEL DU PROJET

### ✅ TERMINÉ - SYSTÈME OPÉRATIONNEL 🎉
- Structure projet complète créée
- Script principal `api_data_transformer.py` COMPLET et fonctionnel
- Classe `APIDataTransformer` avec toutes les méthodes
- Gestion erreurs, logging, export Excel/CSV
- Tests unitaires de base dans `/test/test_api_transformer.py`
- Fichiers config : requirements.txt, .gitignore, documentation
- Répertoires : /logs, /test, /venv créé et fonctionnel
- **✅ Environnement virtuel opérationnel** - Toutes dépendances installées
- **✅ APIs testées avec succès** - Connexions stables et rapides
- **✅ Structure données validée** - Matrice (1000 cols) & Fiches (3 lignes)
- **✅ Exports validés** - 4 fichiers générés (Excel/CSV) prêts à l'emploi

### ✅ SYSTÈME JSON INTELLIGENT BASIQUE 🆕
- **✅ Script `smart_json_downloader.py`** - Nommage intelligent des JSON
- **✅ Dossier `/json`** - Stockage organisé avec timestamps
- **✅ Dictionnaire téléchargé** - `dictionnaire_YYYY.MM.DD_HH.MM.SS.json` (18K lignes)
- **✅ Fiches avec nom inféré** - `Scénarios_Techniques_YYYY.MM.DD_HH.MM.SS.json`
- **✅ Analyse structure automatique** - Système d'inspection JSON fonctionnel

## 🚨 PROBLÈMES CRITIQUES IDENTIFIÉS

### ❌ PROXY API NON COMPRIS
- **TRANSLATION D'URLs** : Le dictionnaire contient des URLs `ra.elyse.energy` mais nos APIs sont `excel-app-prod`
- **MÉCANISME PROXY** : Il y a une translation/proxy entre les deux domaines qui n'est pas documentée
- **CORRESPONDANCE FLOUE** : "fiches-techniques/16" → "Scénarios_Techniques" est probablement incorrecte
- **LOGIQUE DE MAPPING INSUFFISANTE** : Basée sur mots-clés approximatifs sans comprendre le vrai proxy

### ❌ RÉCUPÉRATION PARTIELLE DICTIONNAIRE
- **PAGING MANQUANT** : Le dictionnaire contient 18K lignes mais on ne récupère qu'une partie
- **PAGINATION API** : Aucun système pour récupérer TOUT le dictionnaire via paging
- **DONNÉES INCOMPLÈTES** : Analyse basée sur un dataset partiel, risque de mapping incomplet

## 🎯 PROCHAINES ÉTAPES PRIORITAIRES

### PHASE 1 : RÉCUPÉRATION COMPLÈTE DICTIONNAIRE (URGENT)
1. **🔄 IMPLÉMENTER SYSTÈME DE PAGING**
   - Analyser les paramètres de pagination de l'API matching-matrix
   - Développer une fonction pour récupérer TOUTES les pages du dictionnaire
   - Fusionner tous les résultats en un seul JSON complet
   - Validation du nombre total d'entrées récupérées

2. **📊 ANALYSER STRUCTURE COMPLÈTE**
   - Analyser le dictionnaire complet (toutes les pages)
   - Identifier TOUS les patterns d'URLs `excel-app-prod` vs `ra.elyse.energy`
   - Comprendre le mécanisme de proxy/translation entre les domaines
   - Cartographier les types de ressources disponibles

### PHASE 2 : REVERSE ENGINEERING PROXY (CRITIQUE)
1. **🔍 IDENTIFIER PATTERNS PROXY**
   - Analyser les correspondances URL `ra.elyse.energy` ↔ `excel-app-prod`
   - Identifier les règles de translation du proxy
   - Comprendre comment l'ID ressource est mappé
   - Documenter la logique de conversion

2. **🗺️ CRÉER TABLE DE CORRESPONDANCE**
   - Développer un algorithme de correspondance précis
   - Créer une table de mapping resource-type ↔ sheet-name EXACTE
   - Implémenter validation des correspondances trouvées
   - Gérer les cas d'ambiguïté et les ressources manquantes

### PHASE 3 : TÉLÉCHARGEMENT INTELLIGENT AVANCÉ (MOYEN TERME)
1. **🚀 AMÉLIORER SMART DOWNLOADER**
   - Intégrer le système de paging dans `smart_json_downloader.py`
   - Utiliser la table de correspondance exacte pour le nommage
   - Implémenter validation automatique des noms générés
   - Ajouter support multi-ressources avec batch download

2. **✅ VALIDATION ET TESTS**
   - Tester avec différents IDs de ressources
   - Vérifier cohérence des noms générés vs contenu réel
   - Implémenter tests unitaires pour le système de correspondance
   - Validation end-to-end du pipeline complet

### PHASE 4 : PRODUCTION AVANCÉE (OPTIONNEL)
1. **🔄 AUTOMATISATION ET MONITORING**
   - Scheduling automatique des téléchargements
   - Notification des changements de structure
   - Archive versionnée des JSON historiques
   - Dashboard de monitoring des APIs

## 🔧 COMMANDES TYPE POUR DÉMARRER

### Activation environnement
```powershell
chcp 65001; cd "C:\Users\JulienFernandez\ELYSE ENERGY\EL'IT - Documents\04.VBA addin\2025.07 Refacto ADDIN Json - projet Python"; venv\Scripts\activate
```

### Test système actuel
```powershell
chcp 65001; cd "C:\Users\JulienFernandez\ELYSE ENERGY\EL'IT - Documents\04.VBA addin\2025.07 Refacto ADDIN Json - projet Python"; venv\Scripts\activate; python smart_json_downloader.py
```

### Lancement tests
```powershell
chcp 65001; cd "C:\Users\JulienFernandez\ELYSE ENERGY\EL'IT - Documents\04.VBA addin\2025.07 Refacto ADDIN Json - projet Python"; venv\Scripts\activate; python -m pytest test/
```

## 🛠️ ACTIONS TECHNIQUES IMMÉDIATES

### 1. ANALYSER API PAGINATION
```python
# Tester différents paramètres de pagination sur matching-matrix
# Exemples à tester :
# ?page=1&limit=100
# ?offset=0&limit=1000  
# ?start=0&count=500
```

### 2. COMPRENDRE STRUCTURE PROXY
```python
# Analyser les patterns dans le dictionnaire complet :
# ra.elyse.energy/default/elyse/X → excel-app-prod/.../Y
# Identifier la logique de conversion des IDs
# Documenter tous les types de ressources découverts
```

### 3. DÉVELOPPER PAGING FUNCTION
```python
def download_complete_dictionary(self, matrix_id: int) -> dict:
    """Télécharge TOUT le dictionnaire via pagination"""
    # Implémentation pagination
    # Fusion des résultats
    # Validation complétude
```

## 🚨 POINTS D'ATTENTION CRITIQUES

### Architecture Proxy Non Documentée
- **TRANSLATION INCONNUE** : Le mécanisme proxy `ra.elyse.energy` ↔ `excel-app-prod` n'est pas documenté
- **CORRESPONDANCE ID** : Comment l'ID ressource est-il traduit entre les deux systèmes ?
- **TYPES RESSOURCES** : Quels sont TOUS les types de ressources disponibles via le proxy ?

### Récupération Données Incomplète
- **PAGINATION MANQUANTE** : 18K lignes de dictionnaire mais récupération partielle seulement
- **ANALYSE BIAISÉE** : Toute analyse de correspondance est basée sur un dataset incomplet
- **VALIDATION IMPOSSIBLE** : Impossible de valider les mappings sans le dictionnaire complet

### Solutions Techniques Prioritaires
- **REVERSE ENGINEERING** : Comprendre le proxy en analysant le dictionnaire complet
- **PAGING ROBUSTE** : Implémentation pagination pour récupération exhaustive
- **MAPPING EXACT** : Table de correspondance précise basée sur données complètes
- **TESTS VALIDATION** : Vérification avec multiples IDs de ressources réelles

## 💡 AIDE CONTEXTUELLE POUR LLM

### Fichiers Critiques à Consulter
- **`best_practices.md`** : Règles spécifiques du projet
- **`smart_json_downloader.py`** : Système actuel à améliorer  
- **`json/dictionnaire_*.json`** : Dictionnaire partiel actuel (18K lignes)

### Objectifs Métier
- **Client final** : Utilisateurs Excel migrant vers Python
- **Performance** : APIs rapides mais dictionnaire volumineux  
- **Robustesse** : Gestion d'erreurs, logging centralisé
- **Simplicité** : Interface utilisateur simple et intuitive

### Contraintes Techniques
- **Chemins absolus** : Toujours obligatoires dans ce projet
- **PowerShell** : Format exclusif pour toutes les commandes
- **Python pur** : Pas de scripts dans d'autres langages
- **Logs centralisés** : Mode écrasement dans /logs

### État des Dépendances
- **✅ Environnement virtuel** : Créé et fonctionnel
- **✅ Dépendances** : Toutes installées via requirements.txt
- **✅ APIs** : Testées et opérationnelles
- **✅ Structure** : Projet complet et organisé

### Prochaine Action Recommandée
**DÉMARRER PAR** : Implémentation du système de paging pour récupérer le dictionnaire complet, puis analyser les patterns de proxy pour comprendre la translation d'URLs.
