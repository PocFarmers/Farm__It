#!/usr/bin/env python3
"""
Module utilitaire pour la reprojection et la rasterisation de données géospatiales.
"""

import json
from pathlib import Path
import numpy as np
from shapely.geometry import shape, box, mapping
from shapely.ops import unary_union
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.enums import Resampling as ResamplingEnum


def clean_temperature_data(values, min_temp=-50, max_temp=60, replace_with_mean=True):
    """
    Nettoie les données de température en éliminant les valeurs aberrantes.
    
    Args:
        values (array): Array des valeurs de température
        min_temp (float): Température minimale acceptable (défaut: -50°C)
        max_temp (float): Température maximale acceptable (défaut: 60°C)
        replace_with_mean (bool): Si True, remplace les valeurs aberrantes par la moyenne
    
    Returns:
        array: Données nettoyées
    """
    values = np.array(values, dtype=float)
    
    # Identifier les valeurs aberrantes
    valid_mask = (values >= min_temp) & (values <= max_temp) & ~np.isnan(values)
    aberrant_mask = ~valid_mask
    
    print(f"📊 Nettoyage des températures:")
    print(f"   • Valeurs totales: {len(values)}")
    print(f"   • Valeurs aberrantes: {np.sum(aberrant_mask)}")
    print(f"   • Valeurs valides: {np.sum(valid_mask)}")
    
    if np.sum(aberrant_mask) > 0:
        if replace_with_mean and np.sum(valid_mask) > 0:
            # Calculer la moyenne des valeurs valides
            mean_temp = np.mean(values[valid_mask])
            values[aberrant_mask] = mean_temp
            print(f"   • Valeurs aberrantes remplacées par la moyenne: {mean_temp:.2f}°C")
        else:
            # Remplacer par NaN
            values[aberrant_mask] = np.nan
            print(f"   • Valeurs aberrantes remplacées par NaN")
    
    return values


def convert_temperature_units(values, from_unit='kelvin', to_unit='celsius'):
    """
    Convertit les températures d'une unité à une autre.
    
    Args:
        values (array): Valeurs de température
        from_unit (str): Unité d'origine ('kelvin', 'celsius', 'fahrenheit')
        to_unit (str): Unité de destination ('kelvin', 'celsius', 'fahrenheit')
    
    Returns:
        array: Températures converties
    """
    values = np.array(values, dtype=float)
    
    # Conversion vers Celsius d'abord
    if from_unit.lower() == 'kelvin':
        celsius = values - 273.15
    elif from_unit.lower() == 'fahrenheit':
        celsius = (values - 32) * 5/9
    elif from_unit.lower() == 'celsius':
        celsius = values
    else:
        print(f"⚠️  Unité non reconnue: {from_unit}, pas de conversion")
        return values
    
    # Conversion depuis Celsius vers l'unité cible
    if to_unit.lower() == 'kelvin':
        result = celsius + 273.15
    elif to_unit.lower() == 'fahrenheit':
        result = celsius * 9/5 + 32
    elif to_unit.lower() == 'celsius':
        result = celsius
    else:
        print(f"⚠️  Unité de destination non reconnue: {to_unit}, retour en Celsius")
        result = celsius
    
    print(f"📊 Conversion des températures: {from_unit} → {to_unit}")
    print(f"   • Plage originale: {np.nanmin(values):.2f} à {np.nanmax(values):.2f} {from_unit}")
    print(f"   • Plage convertie: {np.nanmin(result):.2f} à {np.nanmax(result):.2f} {to_unit}")
    
    return result


def process_temperature_pipeline(values, 
                                convert_from='kelvin', 
                                convert_to='celsius',
                                min_temp=-50, 
                                max_temp=60,
                                replace_aberrant=True):
    """
    Pipeline complet de traitement des températures.
    
    Args:
        values (array): Valeurs de température brutes
        convert_from (str): Unité d'origine
        convert_to (str): Unité de destination
        min_temp (float): Température minimale acceptable
        max_temp (float): Température maximale acceptable
        replace_aberrant (bool): Remplacer les valeurs aberrantes
    
    Returns:
        array: Températures traitées
    """
    print("🌡️  Démarrage du pipeline de traitement des températures...")
    
    # Étape 1: Conversion d'unités
    if convert_from != convert_to:
        values = convert_temperature_units(values, convert_from, convert_to)
    
    # Étape 2: Nettoyage des données
    values = clean_temperature_data(values, min_temp, max_temp, replace_aberrant)
    
    print("✅ Pipeline de traitement des températures terminé!")
    return values


def reproject_to_wgs84(input_path, output_path=None):
    """
    Reprojette un fichier raster vers le système de coordonnées WGS84 (EPSG:4326).
    
    Args:
        input_path (str ou Path): Chemin vers le fichier raster d'entrée
        output_path (str ou Path, optionnel): Chemin de sortie. Si non fourni, 
                                            sera dérivé du nom d'entrée avec "_wgs84"
    
    Returns:
        Path: Chemin vers le fichier reprojeté
    """
    input_path = Path(input_path)
    if output_path is None:
        output_path = input_path.with_name(input_path.stem + "_wgs84.tif")
    else:
        output_path = Path(output_path)
    
    dst_crs = "EPSG:4326"  # WGS84
    
    with rasterio.Env(GDAL_TIFF_INTERNAL_MASK=True):
        with rasterio.open(input_path) as src:
            # Calcule la géométrie/transform pour la reprojection
            transform, width, height = calculate_default_transform(
                src.crs, dst_crs, src.width, src.height, *src.bounds
            )
            
            # Prépare le profile de sortie
            profile = src.profile.copy()
            profile.update({
                "crs": dst_crs,
                "transform": transform,
                "width": width,
                "height": height,
                "compress": "lzw",
                "tiled": True,
                "predictor": 2 if profile.get("dtype", "uint16") in ("uint16", "int16", "float32", "float64") else 1,
                "BIGTIFF": "IF_SAFER",
            })
            
            # Conserve nodata si présent
            nodata = src.nodata
            if nodata is not None:
                profile["nodata"] = nodata
            
            # Écrit chaque bande reprojetée
            with rasterio.open(output_path, "w", **profile) as dst:
                for bidx in range(1, src.count + 1):
                    reproject(
                        source=rasterio.band(src, bidx),
                        destination=rasterio.band(dst, bidx),
                        src_transform=src.transform,
                        src_crs=src.crs,
                        dst_transform=transform,
                        dst_crs=dst_crs,
                        resampling=Resampling.bilinear if src.count == 1 else Resampling.nearest,
                        dst_nodata=nodata,
                    )
    
    print(f"✓ Reprojection terminée : {output_path}")
    return output_path


def raster_to_geojson_tiles(aoi_path, raster_path, output_path=None, 
                           process_temperatures=True,
                           convert_from='kelvin', 
                           convert_to='celsius',
                           min_temp=-50, 
                           max_temp=60):
    """
    Convertit un raster en tuiles vectorielles GeoJSON basées sur une zone d'intérêt.
    
    Args:
        aoi_path (str ou Path): Chemin vers le fichier GeoJSON de la zone d'intérêt
        raster_path (str ou Path): Chemin vers le fichier raster
        output_path (str ou Path, optionnel): Chemin de sortie. Si non fourni,
                                            sera "tiled_from_raster.geojson"
        process_temperatures (bool): Si True, traite les températures (conversion + nettoyage)
        convert_from (str): Unité d'origine des températures
        convert_to (str): Unité de destination des températures
        min_temp (float): Température minimale acceptable
        max_temp (float): Température maximale acceptable
    
    Returns:
        Path: Chemin vers le fichier GeoJSON généré
    """
    aoi_path = Path(aoi_path)
    raster_path = Path(raster_path)
    
    if output_path is None:
        output_path = Path("tiled_from_raster.geojson")
    else:
        output_path = Path(output_path)
    
    assert aoi_path.exists(), f"Fichier AOI introuvable: {aoi_path}"
    assert raster_path.exists(), f"Fichier raster introuvable: {raster_path}"
    
    # Charger la zone d'intérêt
    with open(aoi_path, "r", encoding="utf-8") as f:
        gj = json.load(f)
    
    features = []
    if gj.get("type") == "FeatureCollection":
        features = gj["features"]
    elif gj.get("type") == "Feature":
        features = [gj]
    else:
        features = [dict(type="Feature", properties={}, geometry=gj)]
    
    aoi_geoms = [shape(ft["geometry"]) for ft in features if ft.get("geometry")]
    aoi_union = unary_union(aoi_geoms)
    
    # Ouvrir le raster et dériver la taille de tuile à partir de la taille de pixel
    with rasterio.open(raster_path) as src:
        transform = src.transform
        rast_bounds = src.bounds
        px_w = abs(transform.a)
        px_h = abs(transform.e)
        tile_size = max(px_w, px_h)
    
    # Déterminer l'étendue de la grille comme intersection des limites AOI et raster
    minx, miny, maxx, maxy = aoi_union.bounds
    minx = max(minx, rast_bounds.left)
    miny = max(miny, rast_bounds.bottom)
    maxx = min(maxx, rast_bounds.right)
    maxy = min(maxy, rast_bounds.top)
    
    # Générer les tuiles de grille
    xs = np.arange(minx, maxx, tile_size)
    ys = np.arange(miny, maxy, tile_size)
    
    out_features = []
    all_values = []  # Pour collecter toutes les valeurs pour le traitement
    
    with rasterio.open(raster_path) as src:
        for i, x0 in enumerate(xs):
            x1 = min(x0 + tile_size, maxx)
            for j, y0 in enumerate(ys):
                y1 = min(y0 + tile_size, maxy)
                tile = box(x0, y0, x1, y1)
                if not tile.intersects(aoi_union):
                    continue
                tile_clip = tile.intersection(aoi_union)
                if tile_clip.is_empty:
                    continue
                # échantillonner le raster au centroïde de tile_clip
                cen = tile_clip.centroid
                val = list(src.sample([(cen.x, cen.y)]))[0][0]
                try:
                    val = float(val)
                    all_values.append(val)
                except Exception:
                    val = None
                    all_values.append(np.nan)
                
                out_features.append({
                    "type": "Feature",
                    "properties": {"row": j, "col": i, "raster_val": val},
                    "geometry": mapping(tile_clip)
                })
    
    # Traitement des températures si demandé
    if process_temperatures and len(all_values) > 0:
        print("🌡️  Traitement des températures...")
        all_values = np.array(all_values)
        processed_values = process_temperature_pipeline(
            all_values, 
            convert_from=convert_from, 
            convert_to=convert_to,
            min_temp=min_temp, 
            max_temp=max_temp
        )
        
        # Mettre à jour les valeurs dans les features
        value_idx = 0
        for feature in out_features:
            if feature["properties"]["raster_val"] is not None:
                feature["properties"]["raster_val"] = float(processed_values[value_idx])
                value_idx += 1
    
    # Écrire le GeoJSON
    fc = {"type": "FeatureCollection", "features": out_features}
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(fc, f)
    
    print(f"✓ Rasterisation terminée : {output_path}")
    return output_path


def process_raster_pipeline(input_raster_path, aoi_path, output_dir=None,
                           process_temperatures=True,
                           convert_from='kelvin', 
                           convert_to='celsius',
                           min_temp=-50, 
                           max_temp=60):
    """
    Pipeline complet : reprojection + rasterisation + traitement des températures.
    
    Args:
        input_raster_path (str ou Path): Chemin vers le fichier raster d'entrée
        aoi_path (str ou Path): Chemin vers le fichier GeoJSON de la zone d'intérêt
        output_dir (str ou Path, optionnel): Dossier de sortie. Si non fourni,
                                           utilise le dossier parent du raster d'entrée
        process_temperatures (bool): Si True, traite les températures (conversion + nettoyage)
        convert_from (str): Unité d'origine des températures
        convert_to (str): Unité de destination des températures
        min_temp (float): Température minimale acceptable
        max_temp (float): Température maximale acceptable
    
    Returns:
        dict: Dictionnaire avec les chemins des fichiers générés
    """
    input_raster_path = Path(input_raster_path)
    aoi_path = Path(aoi_path)
    
    if output_dir is None:
        output_dir = input_raster_path.parent
    else:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    
    # Étape 1: Reprojection
    reprojected_path = output_dir / f"{input_raster_path.stem}_wgs84.tif"
    reproject_to_wgs84(input_raster_path, reprojected_path)
    
    # Étape 2: Rasterisation avec traitement des températures
    geojson_path = output_dir / "tiled_from_raster.geojson"
    raster_to_geojson_tiles(aoi_path, reprojected_path, geojson_path,
                           process_temperatures=process_temperatures,
                           convert_from=convert_from,
                           convert_to=convert_to,
                           min_temp=min_temp,
                           max_temp=max_temp)
    
    return {
        "input_raster": str(input_raster_path),
        "aoi": str(aoi_path),
        "reprojected_raster": str(reprojected_path),
        "output_geojson": str(geojson_path),
        "output_dir": str(output_dir)
    }
