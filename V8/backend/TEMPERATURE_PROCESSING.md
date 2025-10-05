# Traitement des Températures

Ce document décrit les fonctionnalités de traitement des températures intégrées au pipeline de traitement géospatial.

## 🌡️ Fonctionnalités

### 1. Conversion d'unités
- **Kelvin → Celsius** : `T(°C) = T(K) - 273.15`
- **Fahrenheit → Celsius** : `T(°C) = (T(°F) - 32) × 5/9`
- **Celsius → Kelvin** : `T(K) = T(°C) + 273.15`
- **Celsius → Fahrenheit** : `T(°F) = T(°C) × 9/5 + 32`

### 2. Nettoyage des données
- **Détection des valeurs aberrantes** : Températures en dehors des plages acceptables
- **Remplacement intelligent** : Valeurs aberrantes remplacées par la moyenne des valeurs valides
- **Gestion des valeurs manquantes** : Traitement des NaN

### 3. Paramètres configurables
- **Plages de températures** : Min/max acceptables
- **Unités d'origine/destination** : Support complet Kelvin/Celsius/Fahrenheit
- **Stratégies de remplacement** : Moyenne ou NaN

## 🚀 Utilisation

### Script principal
```bash
# Traitement par défaut (Kelvin → Celsius, -50°C à 60°C)
python3 backend/main.py data/inputs/input.tif

# Conversion personnalisée
python3 backend/main.py data/inputs/input.tif --convert-from kelvin --convert-to celsius

# Plages personnalisées
python3 backend/main.py data/inputs/input.tif --min-temp -30 --max-temp 50

# Désactiver le traitement
python3 backend/main.py data/inputs/input.tif --no-temp-processing
```

### Options disponibles
- `--convert-from` : Unité d'origine (kelvin, celsius, fahrenheit)
- `--convert-to` : Unité de destination (kelvin, celsius, fahrenheit)
- `--min-temp` : Température minimale acceptable
- `--max-temp` : Température maximale acceptable
- `--no-temp-processing` : Désactiver le traitement

## 📊 Exemple de traitement

### Données d'entrée (Kelvin)
```
[298.15, 273.15, 310.15, -1000, 500, 290.15, NaN, 295.15]
```

### Après conversion (Celsius)
```
[25.0, 0.0, 37.0, -1273.15, 226.85, 17.0, NaN, 22.0]
```

### Après nettoyage (valeurs aberrantes remplacées)
```
[25.0, 0.0, 37.0, 20.2, 20.2, 17.0, 20.2, 22.0]
```

## 🔧 Fonctions techniques

### `clean_temperature_data()`
- Détecte les valeurs aberrantes
- Remplace par la moyenne ou NaN
- Statistiques détaillées

### `convert_temperature_units()`
- Conversion bidirectionnelle
- Support multi-unités
- Gestion des erreurs

### `process_temperature_pipeline()`
- Pipeline complet
- Conversion + nettoyage
- Paramètres configurables

## 📈 Statistiques de sortie

Le pipeline fournit des statistiques détaillées :
- Nombre de valeurs traitées
- Valeurs aberrantes détectées
- Plages de températures (avant/après)
- Moyennes et écarts-types

## 🎯 Cas d'usage

### Données satellitaires
- **Conversion Kelvin → Celsius** pour les données de température de surface
- **Nettoyage des pixels aberrants** (valeurs de capteur erronées)
- **Standardisation** des unités pour la visualisation

### Données météorologiques
- **Conversion d'unités** selon les sources
- **Filtrage des valeurs impossibles**
- **Harmonisation** des données multi-sources

## ⚙️ Configuration avancée

### Paramètres par défaut
```python
process_temperature_pipeline(
    values,
    convert_from='kelvin',
    convert_to='celsius',
    min_temp=-50,
    max_temp=60,
    replace_aberrant=True
)
```

### Personnalisation
- Ajuster les plages selon le contexte géographique
- Choisir les unités selon les sources de données
- Configurer les stratégies de remplacement
