# Refactorisation ADDIN JSON vers Python

## Description
Transformation d'un ADDIN VBA existant vers une solution Python moderne pour le traitement de données provenant d'APIs ELYSE ENERGY.

## Fonctionnalités
- Connexion aux APIs de matching-matrix et fiches-techniques
- Transformation et normalisation des données JSON
- Export vers formats Excel/CSV
- Gestion d'erreurs robuste et logging

## Installation

### Prérequis
- Python 3.8+
- Accès aux APIs ELYSE ENERGY

### Configuration
1. Cloner le projet
2. Créer l'environnement virtuel : `python -m venv venv`
3. Activer l'environnement : `venv\Scripts\activate`
4. Installer les dépendances : `pip install -r requirements.txt`

## Utilisation

### Configuration API
Configurer la clé API dans le script principal ou via variable d'environnement.

### Transformation de données
```python
from api_data_transformer import APIDataTransformer

transformer = APIDataTransformer(api_key="votre_cle_api")
matrix_data = transformer.fetch_matching_matrix(6)
fiches_data = transformer.fetch_fiches_techniques(16)
```

## APIs Utilisées
- **Matching Matrix** : `matching-matrix/{id}` - Données de correspondance
- **Fiches Techniques** : `fiches-techniques/{id}` - Données techniques détaillées

## Structure Projet
```
├── api_data_transformer.py    # Script principal
├── requirements.txt           # Dépendances Python
├── logs/                     # Logs d'exécution
├── test/                     # Tests unitaires
└── README.md                 # Cette documentation
```

## État du Projet

### ✅ Terminé
- Structure projet complète
- Script `api_data_transformer.py` fonctionnel avec toutes les méthodes
- Tests unitaires de base
- Configuration Git et dépendances

### 🔧 À Faire
- Résoudre problème permissions environnement virtuel
- Tester connexion APIs réelles
- Adapter transformations selon structure JSON réelle
- Valider exports avec données réelles

### 🚨 Important
**Consulter OBLIGATOIREMENT `action_plan.md`** pour contexte complet et étapes suivantes.
