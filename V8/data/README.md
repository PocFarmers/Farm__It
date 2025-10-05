# Dossier Data - Gestion des données

Ce dossier organise les données d'entrée et de sortie du pipeline de traitement géospatial.

## 📁 Structure

```
data/
├── inputs/          # Données d'entrée
│   ├── *.tif        # Fichiers raster d'entrée
│   └── *.geojson    # Fichiers de zones d'intérêt (AOI)
└── outputs/         # Données de sortie
    ├── *_wgs84.tif  # Rasters reprojetés
    └── *.geojson    # Tuiles vectorielles
```

## 📊 Fichiers actuels

### Inputs :
- `SPL3SMP_E.006_Soil_Moisture_Retrieval_Data_AM_surface_temperature_doy2024220000000_aid0001.tif` - Raster de température original
- `farmit_kinshasa_brazzaville_bean.geojson` - Zone d'intérêt (AOI)

### Outputs :
- `temperature_reprojected_wgs84.tif` - Raster reprojeté en WGS84
- `tiled_from_raster.geojson` - Tuiles vectorielles avec valeurs raster

## 🚀 Utilisation

### Traitement d'un nouveau fichier :
```bash
# Copier votre nouveau raster dans data/inputs/
cp votre_fichier.tif data/inputs/

# Exécuter le pipeline
python3 backend/main.py data/inputs/votre_fichier.tif --aoi data/inputs/farmit_kinshasa_brazzaville_bean.geojson --output-dir data/outputs/
```

### Visualisation :
```bash
# Utiliser le notebook avec les nouveaux fichiers
jupyter notebook carte_interactive.ipynb
```

## 📋 Conventions de nommage

### Inputs :
- `{nom}_original.tif` - Rasters d'entrée
- `{region}_aoi.geojson` - Zones d'intérêt

### Outputs :
- `{nom}_wgs84.tif` - Rasters reprojetés
- `{nom}_tiles.geojson` - Tuiles vectorielles
