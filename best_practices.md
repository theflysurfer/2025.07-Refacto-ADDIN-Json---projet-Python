# Bonnes Pratiques - Projet ELYSE ENERGY

## Structure Projet
- **Fichiers obligatoires à la racine** : readme.md, action_plan.md, best_practices.md
- **Un seul fichier actif par catégorie** : éviter doublons, versions, backups
- **Logs centralisés** : /logs avec un seul fichier actif en mode écrasement
- **Tests** : /test avec un seul fichier actif
- **Environnement virtuel** : "venv" obligatoire, activation systématique

## Développement Python
- **Langage unique** : Python exclusivement (pas de PowerShell, bat, etc.)
- **Dépendances** : requirements.txt maintenu à jour
- **Virtualenv** : Toutes commandes Python préfixées par activation venv
- **Imports** : Structure claire, gestion d'erreurs systématique
- **Logging** : Configuration centralisée, niveaux appropriés

## JSON et Données
- **Nommage intelligent** : `dictionnaire_YYYY.MM.DD_HH.MM.SS.json` pour matrices
- **Correspondance ressources** : Inférence nom depuis structure dictionnaire
- **Timestamp unifié** : Même timestamp pour tous fichiers d'une session
- **Validation mapping** : Vérifier correspondance URL ↔ SheetName
- **Structure analysis** : Analyse automatique des JSON téléchargés
- **CRITIQUE** : Mécanisme de découverte actuel imprécis, nécessite amélioration

## Commandes et Environnement
- **Format PowerShell exclusif** pour toutes les commandes
- **Préfixe Unicode** : "chcp 65001" avant chaque commande
- **Concaténation** : ";" pour chaîner les commandes
- **Chemins absolus** : privilégier sur les chemins relatifs
- **Git** : commits réguliers avec messages explicites

## APIs et Transformation de Données
- **Gestion d'erreurs** : try/catch systématique pour appels API
- **Validation données** : vérification structure avant transformation
- **Format sortie** : pandas DataFrame pour manipulation OU JSON brut pour analyse
- **Configuration** : API keys et URLs externalisées
- **Retry logic** : gestion des timeouts et erreurs réseau
- **Structure JSON** : Inspecter d'abord les clés ['data', 'items', 'results', 'matrix', 'content', 'rows']
- **Normalisation colonnes** : .str.strip().str.lower().str.replace(' ', '_')
- **Logs détaillés** : Tracer chaque étape de transformation pour debug
- **PROBLÈME IDENTIFIÉ** : Mapping URL-ressource → SheetName approximatif, nécessite analyse fine

## Tests et Qualité
- **Tests unitaires** : couverture des cas nominaux et d'erreur
- **Mock APIs** : pour tests sans dépendance externe
- **Validation schémas** : vérification structure JSON
- **Performance** : monitoring temps de traitement

## Git et Versioning
- **.gitignore** : maintenu et adapté au projet
- **Une seule branche** : sauf instruction contraire
- **Messages commits** : format explicite et descriptif
- **Pas de fichiers temporaires** : exclusion logs, cache, etc.
