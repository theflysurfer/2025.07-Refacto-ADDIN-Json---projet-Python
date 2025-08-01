# Plan d'Action - Refactorisation ADDIN JSON vers Python

## 🎯 MISSION DU PROJET
Remplacer un ADDIN VBA Excel existant par une solution Python moderne pour traiter des données provenant d'APIs ELYSE ENERGY et les transformer en formats exploitables (Excel/CSV).

## 📍 CONTEXTE TECHNIQUE COMPLET

### APIs Cibles
- **URL DICT (Matrice)**: `https://excel-app-prod-86675707137.europe-west9.run.app/api/v1/proxy/matching-matrix/6?APIKey=TnJhNXd3b01Rb3IzOTcyaUhzRStrc3ZWcWNiL1RleWhaOHpyRjA1SVNZQjZzR1VFZnAyb3FaeE1EWGVjcHJSYQ==`
- **URL DATA (Fiches)**: `https://excel-app-prod-86675707137.europe-west9.run.app/api/v1/proxy/fiches-techniques/16?APIKey=TnJhNXd3b01Rb3IzOTcyaUhzRStrc3ZWcWNiL1RleWhaOHpyRjA1SVNZQjZzR1VFZnAyb3FaeE1EWGVjcHJSYQ==`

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

### ✅ TERMINÉ
- Structure projet complète créée
- Script principal `api_data_transformer.py` COMPLET et fonctionnel
- Classe `APIDataTransformer` avec toutes les méthodes
- Gestion erreurs, logging, export Excel/CSV
- Tests unitaires de base dans `/test/test_api_transformer.py`
- Fichiers config : requirements.txt, .gitignore, documentation
- Répertoires : /logs, /test, /venv (créé mais problème permissions)

### ❌ À FAIRE PRIORITÉ
1. **Résoudre problème permissions environnement virtuel**
2. **Tester connexion APIs réelles** pour valider structure données
3. **Adapter transformations** selon format réel des réponses JSON
4. **Valider exports** Excel/CSV avec données réelles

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

## 🎯 PROCHAINES ÉTAPES DÉTAILLÉES

### PHASE 1 : VALIDATION TECHNIQUE (URGENT)
1. **Résoudre venv** : Créer nouvel environnement ou utiliser Python global
2. **Test APIs** : Exécuter script, analyser réponses JSON dans logs
3. **Ajuster parsing** : Modifier `transform_matrix_data()` et `transform_fiches_data()` selon structure réelle
4. **Valider exports** : Vérifier fichiers .xlsx et .csv générés

### PHASE 2 : OPTIMISATION
1. **Personnaliser transformations** selon besoins métier spécifiques
2. **Ajouter filtres/agrégations** si nécessaire
3. **Améliorer gestion erreurs** pour cas edge
4. **Performance** : optimiser pour gros volumes

### PHASE 3 : PRODUCTION
1. **Tests complets** avec différents IDs d'APIs
2. **Documentation utilisateur** détaillée
3. **Script de déploiement** ou packaging
4. **Formation utilisateurs** sur migration VBA → Python

## 🚨 POINTS D'ATTENTION

### Problèmes Connus
- **Permissions venv** : Erreur lors création environnement virtuel
- **APIs non testées** : Structure réelle JSON inconnue
- **Chemins longs** : Windows peut avoir des limitations

### Bonnes Pratiques Obligatoires
- **Un seul fichier par type** : pas de versions/backups
- **Logs écrasement** : mode 'w' pas 'a'  
- **Commits réguliers** avec messages explicites
- **PowerShell uniquement** pour commandes
- **Python pur** : pas de scripts bat/ps1

## 💡 AIDE CONTEXTUELLE POUR LLM
- **Consulter** `best_practices.md` pour règles spécifiques
- **Chemins complets** toujours absolus dans ce projet
- **Structure JSON APIs** à découvrir en premier
- **Client final** : utilisateurs Excel migrant vers Python
- **Objectif** : simplicité d'utilisation, robustesse, performance
