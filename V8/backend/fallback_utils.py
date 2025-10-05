#!/usr/bin/env python3
"""
Version de fallback qui utilise les fichiers existants et évite les problèmes de compatibilité.
"""

import json
from pathlib import Path


def check_existing_files():
    """
    Vérifie quels fichiers existent déjà et retourne les chemins disponibles.
    """
    # Fichiers existants possibles
    existing_files = {
        "geojson": [
            "tiled_from_raster.geojson",
            "./tiled_from_raster.geojson"
        ],
        "raster": [
            "temperature_reprojected_wgs84.tif",
            "./temperature_reprojected_wgs84.tif",
            "SPL3SMP_E.006_Soil_Moisture_Retrieval_Data_AM_surface_temperature_doy2024220000000_aid0001_wgs84.tif"
        ],
        "aoi": [
            "farmit_kinshasa_brazzaville_bean.geojson",
            "./farmit_kinshasa_brazzaville_bean.geojson"
        ]
    }
    
    found_files = {}
    
    for file_type, paths in existing_files.items():
        for path in paths:
            if Path(path).exists():
                found_files[file_type] = Path(path)
                break
    
    return found_files


def get_geojson_info(geojson_path):
    """
    Lit un fichier GeoJSON et retourne des informations de base.
    """
    try:
        with open(geojson_path, "r", encoding="utf-8") as f:
            gj = json.load(f)
        
        if gj.get("type") == "FeatureCollection":
            features = gj.get("features", [])
            return {
                "type": "FeatureCollection",
                "feature_count": len(features),
                "features": features
            }
        else:
            return {
                "type": "Feature",
                "feature_count": 1,
                "features": [gj]
            }
    except Exception as e:
        return {"error": str(e)}


def process_with_existing_files():
    """
    Traite les données en utilisant les fichiers existants.
    """
    files = check_existing_files()
    
    if not files.get("geojson"):
        return {
            "error": "Aucun fichier GeoJSON trouvé",
            "available_files": files
        }
    
    geojson_info = get_geojson_info(files["geojson"])
    
    return {
        "success": True,
        "geojson_path": str(files["geojson"]),
        "raster_path": str(files.get("raster", "Non trouvé")),
        "aoi_path": str(files.get("aoi", "Non trouvé")),
        "geojson_info": geojson_info,
        "available_files": files
    }


def create_visualization_data(geojson_path):
    """
    Prépare les données pour la visualisation.
    """
    try:
        with open(geojson_path, "r", encoding="utf-8") as f:
            gj = json.load(f)
        
        features = gj.get("features", [])
        
        # Extraire les propriétés
        properties_data = []
        for ft in features:
            props = ft.get("properties", {})
            properties_data.append(props)
        
        # Statistiques sur raster_val si présent
        raster_values = [p.get("raster_val") for p in properties_data if p.get("raster_val") is not None]
        
        stats = {}
        if raster_values:
            import numpy as np
            values = np.array(raster_values, dtype=float)
            stats = {
                "count": len(values),
                "min": float(np.min(values)),
                "max": float(np.max(values)),
                "mean": float(np.mean(values)),
                "std": float(np.std(values)),
                "median": float(np.median(values))
            }
        
        return {
            "success": True,
            "feature_count": len(features),
            "properties_data": properties_data,
            "raster_stats": stats,
            "geojson": gj
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
