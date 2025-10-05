# Backend pour le traitement des données géospatiales

Ce dossier contient le backend pour le traitement des données géospatiales, incluant la reprojection et la rasterisation.

## Structure

```
backend/
├── __init__.py              # Module principal
├── utils.py                 # Fonctions de reprojection et rasterisation
├── simple_utils.py          # Version simplifiée (fallback)
├── main.py                  # Script principal
├── simple_main.py           # Script principal simplifié
├── fallback_utils.py        # Utilitaires de fallback
├── requirements.txt          # Dépendances
└── README.md               # Ce fichier
```

## Utilisation

### Script principal

```bash
# Utilisation basique
python3 backend/main.py SPL3SMP_E.006_Soil_Moisture_Retrieval_Data_AM_surface_temperature_doy2024220000000_aid0001.tif

# Avec options
python3 backend/main.py input.tif --aoi aoi.geojson --output-dir ./results --verbose
```

### Version simplifiée (recommandée)

```bash
# Version qui évite les problèmes de compatibilité NumPy
python3 backend/simple_main.py input.tif --verbose
```

### Utilisation dans le notebook

Le notebook `visualisation_tuiles.ipynb` a été modifié pour utiliser automatiquement le backend. Il détecte automatiquement les fichiers disponibles et utilise les fonctions appropriées.

## Fonctionnalités

1. **Reprojection automatique** : Conversion vers WGS84 (EPSG:4326)
2. **Rasterisation** : Conversion raster → tuiles vectorielles GeoJSON
3. **Pipeline complet** : Traitement en une seule commande
4. **Fallback intelligent** : Utilise les fichiers existants si le traitement échoue

## Fichiers générés

- `{input}_wgs84.tif` : Raster reprojeté
- `tiled_from_raster.geojson` : Tuiles vectorielles

## Dépendances

- numpy
- pandas
- shapely
- matplotlib
- folium
- notebook
- rasterio

## Notes

- Le backend utilise une approche de fallback pour éviter les problèmes de compatibilité NumPy
- Les fichiers existants sont automatiquement détectés et utilisés
- Le notebook fonctionne avec ou sans le backend
