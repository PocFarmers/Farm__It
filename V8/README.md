# FarmIt - Pipeline de Traitement Géospatial

Application web éducative pour l'agriculture durable avec traitement et visualisation de données de température du sol.

## 🏗️ Structure du projet

```
V8/
├── backend/                 # Backend de traitement
│   ├── main.py             # Script principal
│   ├── utils.py            # Fonctions utilitaires
│   └── requirements.txt    # Dépendances
├── frontend/               # Frontend Vue.js (FarmIt)
│   ├── src/               # Code source Vue.js
│   │   ├── components/    # Composants (carte + dashboard)
│   │   ├── services/      # Services API
│   │   └── styles/        # Styles SCSS
│   ├── public/            # Fichiers publics
│   └── package.json       # Dépendances Node.js
├── data/                   # Données organisées
│   ├── inputs/            # Fichiers d'entrée
│   │   ├── temperature/   # Fichiers TIF de température
│   │   └── moisture/      # Fichiers TIF d'humidité
│   └── outputs/           # Fichiers de sortie
│       ├── temperature_processed_*.geojson  # Données traitées
│       └── temperature_timeseries.geojson   # Série temporelle
├── process_temperature_data.py  # 🆕 Script unifié
├── start_app.sh           # Script de démarrage
└── README.md               # Documentation
```

## 🚀 Utilisation simple

### Traitement des données de température

```bash
# Pipeline complet avec standardisation des grilles
python3 process_all_data.py

# Ou utiliser l'ancien script (sans standardisation)
python3 process_temperature_data.py
```

### Démarrage de l'application web

```bash
# Démarrer l'application FarmIt
./start_app.sh
```

## 🔧 Fonctionnalités

### Backend
- **Reprojection** : Conversion des rasters vers WGS84 (EPSG:4326)
- **Rasterisation** : Conversion raster → GeoJSON vectoriel
- **Traitement des températures** : Conversion Kelvin → Celsius + nettoyage des valeurs aberrantes
- **Série temporelle** : Combinaison de données multi-dates

### Frontend FarmIt
- **Carte interactive** : Visualisation des données de température
- **Dashboard agricole** : Statistiques et graphiques
- **Interface éducative** : Thème agriculture durable
- **Responsive** : Adaptation mobile/desktop

## 📊 Pipeline de traitement

1. **Reprojection** : `reproject.py` (évite les problèmes NumPy/Shapely)
2. **Rasterisation** : `toraster_simple.py` (version simplifiée)
3. **Traitement températures** : `process_temperatures_simple_args.py`
4. **Série temporelle** : Combinaison automatique des données

## 🌡️ Données traitées

- **Conversion** : Kelvin → Celsius
- **Nettoyage** : Élimination des valeurs aberrantes (< -50°C ou > 60°C)
- **Remplacement** : Valeurs aberrantes → température moyenne
- **Résultat** : Températures réalistes (24-26°C)

## 🎯 Résultats

- **Fichiers individuels** : `temperature_processed_YYYY-MM-DD.geojson`
- **Série temporelle** : `temperature_timeseries.geojson`
- **Frontend synchronisé** : Données disponibles automatiquement

## 🛠️ Dépendances

### Backend
```bash
pip install rasterio numpy
```

### Frontend
```bash
cd frontend
npm install
```

## 🚨 Dépannage

### Problèmes NumPy/Shapely
Le pipeline utilise des versions simplifiées qui évitent ces conflits :
- `reproject.py` : Reprojection sans Shapely
- `toraster_simple.py` : Rasterisation simplifiée
- `process_temperatures_simple_args.py` : Traitement sans géospatial

### Erreurs npm
```bash
cd frontend
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

## 📝 Exemple d'utilisation

```bash
# 1. Placer vos fichiers TIF dans data/inputs/temperature/
# 2. Traiter les données
python3 process_temperature_data.py

# 3. Démarrer l'application
./start_app.sh

# 4. Ouvrir http://localhost:3000
```

## 🎓 FarmIt - Jeu Éducatif

FarmIt est conçu comme un outil éducatif pour comprendre l'agriculture durable :
- **Visualisation** des données de température du sol
- **Analyse** des variations temporelles
- **Interface** adaptée aux étudiants et enseignants
- **Thème** rural et agricole