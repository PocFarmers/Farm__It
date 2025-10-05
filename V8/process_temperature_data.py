#!/usr/bin/env python3
"""
Script unifié pour traiter les données de température
Usage: python3 process_temperature_data.py [dossier_entrée]
"""

import os
import sys
import subprocess
import json
import glob
from datetime import datetime
from pathlib import Path

def extract_date_from_filename(filename):
    """Extrait la date du nom de fichier"""
    try:
        # Pour les fichiers TIF originaux (format: doy2024164000000)
        if 'doy' in filename:
            doy_part = filename.split('doy')[1].split('_')[0]
            year = int(doy_part[:4])
            day_of_year = int(doy_part[4:7])
            date_obj = datetime.strptime(f"{year}-{day_of_year:03d}", "%Y-%j")
            return date_obj.strftime("%Y-%m-%d")
        # Pour les fichiers traités (format: temperature_processed_2024-06-12.geojson)
        elif 'temperature_processed_' in filename:
            date_part = filename.split('temperature_processed_')[1].split('.geojson')[0]
            return date_part
    except:
        pass
    return "unknown"

def process_single_file(input_file, output_dir):
    """Traite un seul fichier de température"""
    filename = os.path.basename(input_file)
    date_str = extract_date_from_filename(filename)
    
    print(f"🌡️  {filename}")
    print(f"   📅 Date: {date_str}")
    
    # 1. Reprojection
    reprojected_file = os.path.join(output_dir, f"temp_reprojected_{date_str}.tif")
    print(f"   🔄 Reprojection...")
    
    try:
        subprocess.run(['python3', 'reproject.py', input_file, reprojected_file], 
                      capture_output=True, text=True, check=True)
        print(f"   ✅ Reprojection OK")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Erreur reprojection: {e}")
        return None
    
    # 2. Rasterisation
    geojson_file = os.path.join(output_dir, f"temp_geojson_{date_str}.geojson")
    print(f"   🗺️  Rasterisation...")
    
    try:
        subprocess.run(['python3', 'toraster_polygons.py', reprojected_file, geojson_file], 
                      capture_output=True, text=True, check=True)
        print(f"   ✅ Rasterisation OK")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Erreur rasterisation: {e}")
        return None
    
    # 3. Traitement des températures
    processed_file = os.path.join(output_dir, f"temperature_processed_{date_str}.geojson")
    print(f"   🌡️  Traitement des températures...")
    
    try:
        subprocess.run(['python3', 'process_temperatures_simple_args.py',
                       '--input', geojson_file, '--output', processed_file], 
                      capture_output=True, text=True, check=True)
        print(f"   ✅ Traitement OK")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Erreur traitement: {e}")
        return None
    
    # Nettoyer seulement les fichiers temporaires (pas les fichiers finaux)
    if os.path.exists(reprojected_file):
        os.remove(reprojected_file)
    # Garder geojson_file pour la série temporelle
    
    return processed_file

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
        date = extract_date_from_filename(file)
        if date != "unknown":
            files_with_dates.append((datetime.strptime(date, "%Y-%m-%d"), file))
    
    if len(files_with_dates) == 0:
        print("❌ Aucun fichier avec date valide trouvé")
        return None
    
    files_with_dates.sort(key=lambda x: x[0])
    
    print(f"   📅 {len(files_with_dates)} fichiers à combiner")
    
    # Créer la série temporelle
    timeseries_data = {
        "type": "FeatureCollection",
        "features": [],
        "metadata": {
            "description": "Série temporelle de températures du sol",
            "unit": "celsius",
            "period": {
                "start": files_with_dates[0][0].isoformat(),
                "end": files_with_dates[-1][0].isoformat()
            },
            "total_dates": len(files_with_dates),
            "created": datetime.now().isoformat()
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
    
    # Standardiser les grilles avant de créer la série temporelle
    print(f"   🔧 Standardisation des grilles...")
    try:
        subprocess.run(['python3', 'standardize_geojson.py', output_dir, output_dir], 
                      capture_output=True, text=True, check=True)
        print(f"   ✅ Grilles standardisées")
    except subprocess.CalledProcessError as e:
        print(f"   ⚠️  Erreur standardisation: {e}")
    
    # Sauvegarder la série temporelle
    timeseries_file = os.path.join(output_dir, "temperature_timeseries.geojson")
    with open(timeseries_file, 'w') as f:
        json.dump(timeseries_data, f, indent=2)
    
    print(f"   ✅ Série temporelle créée: {len(timeseries_data['features'])} features")
    
    # Copier vers le frontend
    frontend_file = "frontend/public/data/outputs/temperature_timeseries.geojson"
    if os.path.exists("frontend/public/data/outputs"):
        import shutil
        shutil.copy2(timeseries_file, frontend_file)
        print(f"   📋 Copié vers le frontend")
    
    # Utiliser le fichier le plus récent comme fichier principal
    latest_file = files_with_dates[-1][1]
    main_file = "frontend/public/data/outputs/tiled_from_raster.geojson"
    if os.path.exists("frontend/public/data/outputs"):
        import shutil
        shutil.copy2(latest_file, main_file)
        print(f"   📋 Fichier principal mis à jour")
    
    return timeseries_file

def main():
    print("🌡️  TRAITEMENT UNIFIÉ DES DONNÉES DE TEMPÉRATURE")
    print("=" * 60)
    
    # Déterminer le dossier d'entrée
    if len(sys.argv) > 1:
        input_dir = sys.argv[1]
    else:
        input_dir = "data/inputs/temperature"
    
    if not os.path.exists(input_dir):
        print(f"❌ Dossier d'entrée non trouvé: {input_dir}")
        print("Usage: python3 process_temperature_data.py [dossier_entrée]")
        sys.exit(1)
    
    # Créer le dossier de sortie
    output_dir = "data/outputs"
    os.makedirs(output_dir, exist_ok=True)
    
    # Lister les fichiers TIF
    tif_files = glob.glob(os.path.join(input_dir, "*.tif"))
    print(f"📁 {len(tif_files)} fichiers trouvés dans {input_dir}")
    
    if not tif_files:
        print("❌ Aucun fichier TIF trouvé")
        sys.exit(1)
    
    # Traiter chaque fichier
    successful_files = []
    failed_files = []
    
    for i, tif_file in enumerate(tif_files, 1):
        print(f"\n📊 Progression: {i}/{len(tif_files)}")
        
        result = process_single_file(tif_file, output_dir)
        
        if result:
            successful_files.append(result)
            print(f"   ✅ Succès")
        else:
            failed_files.append(tif_file)
            print(f"   ❌ Échec")
    
    # Résumé
    print(f"\n{'='*60}")
    print(f"📊 RÉSUMÉ")
    print(f"{'='*60}")
    print(f"✅ Fichiers traités: {len(successful_files)}")
    print(f"❌ Fichiers échoués: {len(failed_files)}")
    
    if successful_files:
        # Créer la série temporelle
        timeseries_file = create_timeseries(output_dir)
        
        if timeseries_file:
            print(f"\n🎉 Traitement terminé !")
            print(f"📁 Fichiers dans: {output_dir}")
            print(f"📊 Série temporelle: {timeseries_file}")
            print(f"🌐 Frontend synchronisé")
        else:
            print(f"\n⚠️  Traitement partiel - série temporelle non créée")
    else:
        print(f"\n❌ Aucun fichier traité avec succès")

if __name__ == "__main__":
    main()
