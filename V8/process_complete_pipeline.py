#!/usr/bin/env python3
"""
Pipeline complet de traitement des données de température
Inclut : reprojection, rasterisation, traitement des températures, 
standardisation des grilles, et création de la série temporelle
"""

import os
import sys
import json
import glob
import subprocess
import numpy as np
import shutil
from datetime import datetime

def extract_date_from_filename(filename):
    """Extrait la date du nom de fichier TIF"""
    basename = os.path.basename(filename)
    
    # Format: SPL3SMP_E.006_Soil_Moisture_Retrieval_Data_AM_surface_temperature_doyYYYYDDD000000_aid0001.tif
    if 'doy' in basename:
        try:
            # Extraire YYYY et DDD
            doy_start = basename.find('doy') + 3
            year = int(basename[doy_start:doy_start+4])
            day_of_year = int(basename[doy_start+4:doy_start+7])
            
            # Convertir DOY en date
            from datetime import timedelta
            date = datetime(year, 1, 1) + timedelta(days=day_of_year-1)
            return date
        except Exception as e:
            print(f"     ⚠️  Erreur extraction date: {e}")
            pass
    
    return None

def create_standard_grid():
    """Crée une grille standard basée sur les limites de Kinshasa"""
    
    # Limites approximatives de la zone de Kinshasa
    min_lon, max_lon = 15.3, 15.6
    min_lat, max_lat = -4.4, -4.0
    
    # Créer une grille de 7x7 (comme les rasters originaux)
    grid_size = 7
    lon_step = (max_lon - min_lon) / grid_size
    lat_step = (max_lat - min_lat) / grid_size
    
    grid_features = []
    
    for row in range(grid_size):
        for col in range(grid_size):
            # Calculer les coordonnées du coin supérieur gauche
            left = min_lon + col * lon_step
            top = max_lat - row * lat_step
            right = left + lon_step
            bottom = top - lat_step
            
            # Créer un polygone carré
            coordinates = [
                [
                    [left, bottom],   # Coin bas-gauche
                    [right, bottom],  # Coin bas-droit
                    [right, top],     # Coin haut-droit
                    [left, top],      # Coin haut-gauche
                    [left, bottom]    # Fermer le polygone
                ]
            ]
            
            feature = {
                "type": "Feature",
                "geometry": {
                    "type": "Polygon",
                    "coordinates": coordinates
                },
                "properties": {
                    "raster_val": None,  # Sera rempli avec les données ou la moyenne
                    "row": row,
                    "col": col,
                    "grid_id": f"{row}_{col}"
                }
            }
            grid_features.append(feature)
    
    return grid_features

def standardize_geojson(input_file, output_file):
    """Standardise un fichier GeoJSON pour avoir une grille complète"""
    
    print(f"   📁 Standardisation: {os.path.basename(input_file)}")
    
    try:
        # Charger le GeoJSON existant
        with open(input_file, 'r') as f:
            geojson = json.load(f)
        
        if not geojson.get('features'):
            print("     ❌ Aucune feature trouvée")
            return False
        
        existing_features = geojson['features']
        print(f"     📊 {len(existing_features)} features existantes")
        
        # Extraire les températures valides
        valid_temperatures = []
        for feature in existing_features:
            if feature.get('properties', {}).get('raster_val') is not None:
                temp = feature['properties']['raster_val']
                if not np.isnan(temp) and temp != -9999:
                    valid_temperatures.append(temp)
        
        if not valid_temperatures:
            print("     ❌ Aucune température valide trouvée")
            return False
        
        # Calculer la moyenne
        mean_temperature = np.mean(valid_temperatures)
        print(f"     📈 Température moyenne: {mean_temperature:.2f}°C")
        
        # Créer la grille standard
        grid_features = create_standard_grid()
        
        # Créer un dictionnaire des données existantes par position
        existing_data = {}
        for feature in existing_features:
            row = feature.get('properties', {}).get('row')
            col = feature.get('properties', {}).get('col')
            temp = feature.get('properties', {}).get('raster_val')
            
            if row is not None and col is not None and temp is not None:
                if not np.isnan(temp) and temp != -9999:
                    existing_data[(row, col)] = temp
        
        # Remplir la grille standard
        filled_count = 0
        missing_count = 0
        
        for feature in grid_features:
            row = feature['properties']['row']
            col = feature['properties']['col']
            
            if (row, col) in existing_data:
                # Utiliser les données existantes
                feature['properties']['raster_val'] = float(existing_data[(row, col)])
                filled_count += 1
            else:
                # Remplir avec la moyenne
                feature['properties']['raster_val'] = float(mean_temperature)
                missing_count += 1
        
        print(f"     🔧 {filled_count} cases avec données, {missing_count} cases complétées")
        
        # Créer le GeoJSON standardisé
        standardized_geojson = {
            "type": "FeatureCollection",
            "features": grid_features
        }
        
        # Sauvegarder
        with open(output_file, 'w') as f:
            json.dump(standardized_geojson, f, indent=2)
        
        print(f"     ✅ GeoJSON standardisé sauvegardé")
        return True
        
    except Exception as e:
        print(f"     ❌ Erreur: {e}")
        return False

def process_single_file(tif_file, output_dir):
    """Traite un seul fichier TIF complet"""
    
    filename = os.path.basename(tif_file)
    print(f"🌡️  {filename}")
    
    # 1. Extraire la date
    date = extract_date_from_filename(tif_file)
    if not date:
        print(f"   ❌ Impossible d'extraire la date de {filename}")
        return None
    
    date_str = date.strftime('%Y-%m-%d')
    print(f"   📅 Date: {date_str}")
    
    # 2. Reprojection
    print(f"   🔄 Reprojection...")
    reprojected_file = os.path.join(output_dir, f"temp_reprojected_{date_str}.tif")
    
    try:
        subprocess.run(['python3', 'reproject.py', tif_file, reprojected_file], 
                      capture_output=True, text=True, check=True)
        print(f"   ✅ Reprojection OK")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Erreur reprojection: {e}")
        return None
    
    # 3. Rasterisation avec polygones
    print(f"   🗺️  Rasterisation...")
    geojson_file = os.path.join(output_dir, f"temp_geojson_{date_str}.geojson")
    
    try:
        subprocess.run(['python3', 'toraster_polygons.py', reprojected_file, geojson_file], 
                      capture_output=True, text=True, check=True)
        print(f"   ✅ Rasterisation OK")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Erreur rasterisation: {e}")
        return None
    
    # 4. Traitement des températures
    print(f"   🌡️  Traitement des températures...")
    processed_file = os.path.join(output_dir, f"temperature_processed_{date_str}.geojson")
    
    try:
        subprocess.run(['python3', 'process_temperatures_simple_args.py', 
                       '--input', geojson_file, '--output', processed_file], 
                      capture_output=True, text=True, check=True)
        print(f"   ✅ Traitement OK")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Erreur traitement: {e}")
        return None
    
    # 5. Standardisation de la grille
    standardized_file = os.path.join(output_dir, f"temperature_standardized_{date_str}.geojson")
    if not standardize_geojson(processed_file, standardized_file):
        print(f"   ❌ Erreur standardisation")
        return None
    
    # 6. Nettoyage des fichiers temporaires
    try:
        os.remove(reprojected_file)
        os.remove(geojson_file)
        os.remove(processed_file)  # Remplacé par le fichier standardisé
    except:
        pass
    
    # Renommer le fichier standardisé
    final_file = os.path.join(output_dir, f"temperature_processed_{date_str}.geojson")
    os.rename(standardized_file, final_file)
    
    print(f"   ✅ Succès")
    return final_file

def create_timeseries(output_dir):
    """Crée la série temporelle finale"""
    print(f"\n📊 Création de la série temporelle...")
    
    # Trouver tous les fichiers traités
    pattern = os.path.join(output_dir, "temperature_processed_*.geojson")
    files = glob.glob(pattern)
    
    if not files:
        print("❌ Aucun fichier traité trouvé")
        return None
    
    # Trier par date
    files_with_dates = []
    for file in files:
        filename = os.path.basename(file)
        date_str = filename.replace('temperature_processed_', '').replace('.geojson', '')
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d')
            files_with_dates.append((date, file))
        except:
            print(f"   ⚠️  Erreur date: {filename}")
    
    files_with_dates.sort(key=lambda x: x[0])
    
    if not files_with_dates:
        print("❌ Aucune date valide trouvée")
        return None
    
    print(f"   📅 {len(files_with_dates)} fichiers à combiner")
    
    # Créer la série temporelle
    timeseries_data = {
        'type': 'FeatureCollection',
        'features': [],
        'metadata': {
            'description': 'Série temporelle de température standardisée',
            'start': files_with_dates[0][0].isoformat(),
            'end': files_with_dates[-1][0].isoformat(),
            'total_dates': len(files_with_dates),
            'created': datetime.now().isoformat()
        }
    }
    
    # Combiner tous les fichiers
    for date, file in files_with_dates:
        try:
            with open(file, 'r') as f:
                data = json.load(f)
            
            for feature in data['features']:
                if 'properties' in feature:
                    feature['properties']['date'] = date.isoformat()
                    feature['properties']['date_str'] = date.strftime('%Y-%m-%d')
                    feature['properties']['day_of_year'] = date.timetuple().tm_yday
                
                timeseries_data['features'].append(feature)
            
        except Exception as e:
            print(f"   ⚠️  Erreur avec {file}: {e}")
    
    # Sauvegarder la série temporelle
    timeseries_file = os.path.join(output_dir, "temperature_timeseries.geojson")
    with open(timeseries_file, 'w') as f:
        json.dump(timeseries_data, f, indent=2)
    
    print(f"   ✅ Série temporelle créée: {len(timeseries_data['features'])} features")
    
    # Copier vers le frontend
    frontend_file = "frontend/public/data/outputs/temperature_timeseries.geojson"
    if os.path.exists("frontend/public/data/outputs"):
        shutil.copy2(timeseries_file, frontend_file)
        print(f"   📋 Copié vers le frontend")
    
    # Copier le fichier principal aussi
    main_file = "frontend/public/data/outputs/tiled_from_raster.geojson"
    if files_with_dates:
        latest_file = files_with_dates[-1][1]
        shutil.copy2(latest_file, main_file)
        print(f"   📋 Fichier principal mis à jour")
    
    return timeseries_file

def main():
    print("🌡️  PIPELINE COMPLET DE TRAITEMENT DES DONNÉES DE TEMPÉRATURE")
    print("=" * 70)
    
    # Vérifier les répertoires
    input_dir = "data/inputs/temperature"
    output_dir = "data/outputs"
    
    if not os.path.exists(input_dir):
        print(f"❌ Répertoire d'entrée non trouvé: {input_dir}")
        sys.exit(1)
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Trouver tous les fichiers TIF
    tif_files = glob.glob(os.path.join(input_dir, "*.tif"))
    
    if not tif_files:
        print(f"❌ Aucun fichier TIF trouvé dans {input_dir}")
        sys.exit(1)
    
    print(f"📁 {len(tif_files)} fichiers trouvés dans {input_dir}")
    
    # Traiter chaque fichier
    processed_files = []
    failed_files = []
    
    for i, tif_file in enumerate(tif_files, 1):
        print(f"\n📊 Progression: {i}/{len(tif_files)}")
        
        result = process_single_file(tif_file, output_dir)
        if result:
            processed_files.append(result)
        else:
            failed_files.append(tif_file)
    
    # Créer la série temporelle
    if processed_files:
        timeseries_file = create_timeseries(output_dir)
        if timeseries_file:
            print(f"\n🎉 Pipeline terminé avec succès!")
            print(f"📁 Fichiers traités: {len(processed_files)}")
            print(f"📊 Série temporelle: {timeseries_file}")
        else:
            print(f"\n❌ Échec de la création de la série temporelle")
    else:
        print(f"\n❌ Aucun fichier traité avec succès")
    
    if failed_files:
        print(f"❌ Fichiers échoués: {len(failed_files)}")
        for file in failed_files:
            print(f"   - {os.path.basename(file)}")

if __name__ == "__main__":
    main()
