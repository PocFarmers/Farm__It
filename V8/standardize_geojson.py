#!/usr/bin/env python3
"""
Script pour standardiser les GeoJSON - créer une grille complète
pour chaque date avec toutes les cases, même celles sans données
"""

import sys
import json
import numpy as np
import os
import glob
from datetime import datetime

def create_standard_grid():
    """Crée une grille standard basée sur les limites de Kinshasa"""
    
    # Limites approximatives de la zone de Kinshasa (basées sur le fichier original)
    # Ces coordonnées couvrent la zone de Kinshasa-Brazzaville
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
    
    print(f"📁 Standardisation: {os.path.basename(input_file)}")
    
    try:
        # Charger le GeoJSON existant
        with open(input_file, 'r') as f:
            geojson = json.load(f)
        
        if not geojson.get('features'):
            print("   ❌ Aucune feature trouvée")
            return False
        
        existing_features = geojson['features']
        print(f"   📊 {len(existing_features)} features existantes")
        
        # Extraire les températures valides
        valid_temperatures = []
        for feature in existing_features:
            if feature.get('properties', {}).get('raster_val') is not None:
                temp = feature['properties']['raster_val']
                if not np.isnan(temp) and temp != -9999:
                    valid_temperatures.append(temp)
        
        if not valid_temperatures:
            print("   ❌ Aucune température valide trouvée")
            return False
        
        # Calculer la moyenne
        mean_temperature = np.mean(valid_temperatures)
        print(f"   📈 Température moyenne: {mean_temperature:.2f}°C")
        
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
        
        print(f"   🔧 {filled_count} cases avec données, {missing_count} cases complétées")
        
        # Créer le GeoJSON standardisé
        standardized_geojson = {
            "type": "FeatureCollection",
            "features": grid_features
        }
        
        # Sauvegarder
        with open(output_file, 'w') as f:
            json.dump(standardized_geojson, f, indent=2)
        
        print(f"   ✅ GeoJSON standardisé sauvegardé: {os.path.basename(output_file)}")
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        return False

def standardize_all_geojson_files(input_dir, output_dir):
    """Standardise tous les fichiers GeoJSON dans un répertoire"""
    
    print(f"🔧 STANDARDISATION DES GRILLES")
    print("=" * 50)
    
    # Trouver tous les fichiers GeoJSON traités
    pattern = os.path.join(input_dir, "temperature_processed_*.geojson")
    files = glob.glob(pattern)
    
    if not files:
        print("❌ Aucun fichier GeoJSON traité trouvé")
        return False
    
    print(f"📁 {len(files)} fichiers à standardiser")
    
    success_count = 0
    for file_path in files:
        filename = os.path.basename(file_path)
        output_file = os.path.join(output_dir, filename)
        
        if standardize_geojson(file_path, output_file):
            success_count += 1
        else:
            print(f"   ❌ Échec pour {filename}")
    
    print(f"\n📊 RÉSUMÉ")
    print("=" * 30)
    print(f"✅ Fichiers standardisés: {success_count}")
    print(f"❌ Fichiers échoués: {len(files) - success_count}")
    
    return success_count > 0

def main():
    if len(sys.argv) != 3:
        print("Usage: python3 standardize_geojson.py <input_dir> <output_dir>")
        print("Exemple: python3 standardize_geojson.py data/outputs data/outputs")
        sys.exit(1)
    
    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    
    # Créer le répertoire de sortie s'il n'existe pas
    os.makedirs(output_dir, exist_ok=True)
    
    success = standardize_all_geojson_files(input_dir, output_dir)
    
    if success:
        print("\n🎉 Standardisation terminée avec succès!")
    else:
        print("\n❌ Échec de la standardisation")
        sys.exit(1)

if __name__ == "__main__":
    main()
