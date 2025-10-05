#!/usr/bin/env python3
"""
Script pour compléter les données manquantes dans les GeoJSON
Remplit les cases vides avec la valeur moyenne des cases qui ont des données
"""

import sys
import json
import numpy as np
import os
import glob

def complete_missing_data_in_geojson(input_file, output_file):
    """Complète les données manquantes dans un fichier GeoJSON"""
    
    print(f"📁 Lecture du GeoJSON: {input_file}")
    
    try:
        # Charger le GeoJSON
        with open(input_file, 'r') as f:
            geojson = json.load(f)
        
        if not geojson.get('features'):
            print("   ❌ Aucune feature trouvée")
            return False
        
        features = geojson['features']
        print(f"   📊 {len(features)} features trouvées")
        
        # Extraire toutes les valeurs de température valides
        valid_temperatures = []
        for feature in features:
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
        print(f"   📊 {len(valid_temperatures)} valeurs valides sur {len(features)} features")
        
        # Compter les données manquantes
        missing_count = 0
        for feature in features:
            if (feature.get('properties', {}).get('raster_val') is None or 
                np.isnan(feature['properties'].get('raster_val', np.nan)) or
                feature['properties'].get('raster_val') == -9999):
                missing_count += 1
                # Remplir avec la moyenne
                feature['properties']['raster_val'] = float(mean_temperature)
        
        print(f"   🔧 {missing_count} données manquantes complétées")
        
        # Sauvegarder le GeoJSON complété
        with open(output_file, 'w') as f:
            json.dump(geojson, f, indent=2)
        
        print(f"   ✅ GeoJSON complété sauvegardé: {output_file}")
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        return False

def complete_all_geojson_files(input_dir, output_dir):
    """Complète tous les fichiers GeoJSON dans un répertoire"""
    
    print(f"🔧 COMPLÉTION DES DONNÉES MANQUANTES")
    print("=" * 50)
    
    # Trouver tous les fichiers GeoJSON traités
    pattern = os.path.join(input_dir, "temperature_processed_*.geojson")
    files = glob.glob(pattern)
    
    if not files:
        print("❌ Aucun fichier GeoJSON traité trouvé")
        return False
    
    print(f"📁 {len(files)} fichiers à traiter")
    
    success_count = 0
    for file_path in files:
        filename = os.path.basename(file_path)
        output_file = os.path.join(output_dir, filename)
        
        print(f"\n📊 Traitement: {filename}")
        if complete_missing_data_in_geojson(file_path, output_file):
            success_count += 1
        else:
            print(f"   ❌ Échec pour {filename}")
    
    print(f"\n📊 RÉSUMÉ")
    print("=" * 30)
    print(f"✅ Fichiers complétés: {success_count}")
    print(f"❌ Fichiers échoués: {len(files) - success_count}")
    
    return success_count > 0

def main():
    if len(sys.argv) != 3:
        print("Usage: python3 complete_missing_data.py <input_dir> <output_dir>")
        print("Exemple: python3 complete_missing_data.py data/outputs data/outputs")
        sys.exit(1)
    
    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    
    # Créer le répertoire de sortie s'il n'existe pas
    os.makedirs(output_dir, exist_ok=True)
    
    success = complete_all_geojson_files(input_dir, output_dir)
    
    if success:
        print("\n🎉 Complétion terminée avec succès!")
    else:
        print("\n❌ Échec de la complétion")
        sys.exit(1)

if __name__ == "__main__":
    main()
