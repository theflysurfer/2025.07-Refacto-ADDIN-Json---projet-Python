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

### ✅ NOUVEAU - SYSTÈME JSON INTELLIGENT 🆕
- **✅ Script `smart_json_downloader.py`** - Nommage intelligent des JSON
- **✅ Dossier `/json`** - Stockage organisé avec timestamps
- **✅ Dictionnaire téléchargé** - `dictionnaire_YYYY.MM.DD_HH.MM.SS.json`
- **✅ Fiches avec nom inféré** - `Scénarios_Techniques_YYYY.MM.DD_HH.MM.SS.json`
- **✅ Analyse structure automatique** - 61 URLs uniques découvertes
- **✅ Correspondance par mots-clés** - Logique de mapping fonctionnelle

### ⚠️ PROBLÈME IDENTIFIÉ - MÉCANISME DE DÉCOUVERTE
- **❌ Correspondance imparfaite** : "fiches-techniques/16" → "Scénarios Techniques"
- **❌ Logique de mapping insuffisante** : Basée sur mots-clés approximatifs
- **❌ Structure réelle non comprise** : Relation URL API ↔ Sheet Name floue
- **⚠️ BESOIN CRITIQUE** : Analyser finement la structure du dictionnaire pour comprendre le vrai mapping

## 🔧 COMMANDES TYPE POUR CONTINUER

### Activation environnement (si résolu)
```powershell
chcp 65001; cd "C:\Users\JulienFernandez\ELYSE ENERGY\EL'IT - Documents\04.VBA addin\2025.07 Refacto ADDIN Json - projet Python"; venv\Scripts\activate; pip install -r requirements.txt
```

### Test du script
```powershell
chcp 65001; cd "C:\Users\JulienFernandez\ELYSE ENERGY\EL'IT - Documents\04.VBA addin\2025.07 Refacto ADDIN Json - projet Python"; python api_data_transformer.py
```

### Lancement tests
```powershell
chcp 65001; cd "C:\Users\JulienFernandez\ELYSE ENERGY\EL'IT - Documents\04.VBA addin\2025.07 Refacto ADDIN Json - projet Python"; python -m pytest test/
```

## 🎯 PROCHAINES ÉTAPES PRIORITAIRES

### PHASE 1 : CORRECTION MÉCANISME DÉCOUVERTE (URGENT)
1. **🔍 ANALYSER STRUCTURE DICTIONNAIRE** 
   - Comprendre la vraie relation entre API URLs et Sheet Names
   - Identifier les patterns de correspondance exacts
   - Cartographier les types de ressources disponibles
   
2. **🛠️ AMÉLIORER LOGIQUE MAPPING**
   - Développer un algorithme de correspondance plus précis
   - Créer une table de correspondance type-ressource ↔ sheet-name
   - Implémenter validation des correspondances trouvées
   
3. **✅ VALIDER NOMMAGE**
   - Tester avec différents IDs de ressources
   - Vérifier cohérence des noms générés
   - Assurer l'unicité et la lisibilité des fichiers

### PHASE 2 : EXTENSION SYSTÈME (MOYEN TERME)
1. **🚀 AUTOMATISATION MULTI-RESSOURCES**
   - Support de multiples types d'APIs simultanément
   - Batch download avec nommage cohérent
   - Gestion d'erreurs robuste pour ressources manquantes

2. **📊 OUTILS D'ANALYSE JSON**
   - Scripts d'analyse comparative des structures
   - Extraction automatique des métadonnées importantes
   - Rapports de changements entre versions

### PHASE 3 : PRODUCTION AVANCÉE (OPTIONNEL)
1. **🔄 INTÉGRATION WORKFLOW**
   - Scheduling automatique des téléchargements
   - Notification des changements de structure
   - Archive versionnée des JSON historiques

## 🚨 POINTS D'ATTENTION CRITIQUES

### Problème de Découverte Identifié
- **MAPPING IMPRÉCIS** : La correspondance "fiches-techniques/16" → "Scénarios Techniques" est probablement incorrecte
- **LOGIQUE FLOUE** : Les mots-clés ne garantissent pas la bonne correspondance
- **STRUCTURE INCONNUE** : La vraie relation entre les APIs et les sheet names du dictionnaire n'est pas comprise
- **VALIDATION MANQUANTE** : Aucune vérification que le nom inféré correspond à la vraie ressource

### Risques Actuels
- **Nommage incorrect** des fichiers JSON téléchargés
- **Confusion possible** entre différents types de ressources
- **Perte de traçabilité** entre fichier et contenu réel

### Solutions Techniques Recommandées
- **Analyse approfondie** de la structure du dictionnaire (1000 entrées)
- **Reverse engineering** des correspondances API ↔ Sheet
- **Table de mapping** manuelle si nécessaire pour les ressources critiques
- **Tests de validation** avec plusieurs IDs différents

## 💡 AIDE CONTEXTUELLE POUR LLM
- **Consulter** `best_practices.md` pour règles spécifiques
- **Chemins complets** toujours absolus dans ce projet
- **Structure JSON APIs** à découvrir en premier
- **Client final** : utilisateurs Excel migrant vers Python
- **Objectif** : simplicité d'utilisation, robustesse, performance
