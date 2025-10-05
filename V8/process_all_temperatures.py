#!/usr/bin/env python3
"""
Script pour traiter tous les fichiers de température en utilisant la méthode qui fonctionne.
Évite les problèmes NumPy/Shapely en utilisant reproject.py et process_temperatures_simple.py
"""

import os
import sys
import subprocess
import json
import glob
from datetime import datetime

def extract_date_from_filename(filename):
    """Extrait la date du nom de fichier"""
    try:
        # Format: doy2024164000000
        if 'doy' in filename:
            doy_part = filename.split('doy')[1].split('_')[0]
            year = int(doy_part[:4])
            day_of_year = int(doy_part[4:7])
            
            # Convertir DOY en date
            date_obj = datetime.strptime(f"{year}-{day_of_year:03d}", "%Y-%j")
            return date_obj.strftime("%Y-%m-%d")
    except:
        pass
    return "unknown"

def process_single_temperature_file(input_file, output_dir):
    """Traite un seul fichier de température"""
    print(f"\n🌡️  Traitement de: {os.path.basename(input_file)}")
    
    # Extraire la date
    date_str = extract_date_from_filename(input_file)
    print(f"   📅 Date: {date_str}")
    
    # 1. Reprojection avec reproject.py
    reprojected_file = os.path.join(output_dir, f"temp_reprojected_{date_str}.tif")
    print(f"   🔄 Reprojection...")
    
    try:
        result = subprocess.run([
            'python3', 'reproject.py', 
            input_file, 
            reprojected_file
        ], capture_output=True, text=True, check=True)
        print(f"   ✅ Reprojection réussie")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Erreur reprojection: {e}")
        return None
    
    # 2. Rasterisation avec toraster.py
    geojson_file = os.path.join(output_dir, f"temp_geojson_{date_str}.geojson")
    print(f"   🗺️  Rasterisation...")
    
    try:
        result = subprocess.run([
            'python3', 'toraster_simple.py', 
            reprojected_file, 
            geojson_file
        ], capture_output=True, text=True, check=True)
        print(f"   ✅ Rasterisation réussie")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Erreur rasterisation: {e}")
        return None
    
    # 3. Traitement des températures avec process_temperatures_simple.py
    processed_file = os.path.join(output_dir, f"temperature_processed_{date_str}.geojson")
    print(f"   🌡️  Traitement des températures...")
    
    try:
        result = subprocess.run([
            'python3', 'process_temperatures_simple_args.py',
            '--input', geojson_file,
            '--output', processed_file
        ], capture_output=True, text=True, check=True)
        print(f"   ✅ Traitement des températures réussi")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Erreur traitement températures: {e}")
        return None
    
    # Nettoyer les fichiers temporaires
    if os.path.exists(reprojected_file):
        os.remove(reprojected_file)
    if os.path.exists(geojson_file):
        os.remove(geojson_file)
    
    return processed_file

def main():
    print("🌡️  TRAITEMENT DE TOUS LES FICHIERS DE TEMPÉRATURE")
    print("=" * 60)
    
    # Vérifier les dossiers
    input_dir = "data/inputs/temperature"
    output_dir = "data/outputs"
    
    if not os.path.exists(input_dir):
        print(f"❌ Dossier d'entrée non trouvé: {input_dir}")
        return
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Lister tous les fichiers TIF
    tif_files = glob.glob(os.path.join(input_dir, "*.tif"))
    print(f"📁 {len(tif_files)} fichiers de température trouvés")
    
    if not tif_files:
        print("❌ Aucun fichier TIF trouvé")
        return
    
    # Traiter chaque fichier
    successful_files = []
    failed_files = []
    
    for i, tif_file in enumerate(tif_files, 1):
        print(f"\n📊 Progression: {i}/{len(tif_files)}")
        
        result = process_single_temperature_file(tif_file, output_dir)
        
        if result:
            successful_files.append(result)
            print(f"   ✅ Succès: {os.path.basename(result)}")
        else:
            failed_files.append(tif_file)
            print(f"   ❌ Échec: {os.path.basename(tif_file)}")
    
    # Résumé
    print("\n" + "=" * 60)
    print("📊 RÉSUMÉ DU TRAITEMENT")
    print("=" * 60)
    print(f"✅ Fichiers traités avec succès: {len(successful_files)}")
    print(f"❌ Fichiers échoués: {len(failed_files)}")
    
    if successful_files:
        print(f"\n📁 Fichiers de sortie créés dans: {output_dir}")
        for file in successful_files:
            print(f"   - {os.path.basename(file)}")
    
    if failed_files:
        print(f"\n❌ Fichiers échoués:")
        for file in failed_files:
            print(f"   - {os.path.basename(file)}")
    
    # Créer un fichier de métadonnées
    metadata = {
        "processing_date": datetime.now().isoformat(),
        "total_files": len(tif_files),
        "successful": len(successful_files),
        "failed": len(failed_files),
        "successful_files": [os.path.basename(f) for f in successful_files],
        "failed_files": [os.path.basename(f) for f in failed_files]
    }
    
    metadata_file = os.path.join(output_dir, "temperature_processing_metadata.json")
    with open(metadata_file, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\n📄 Métadonnées sauvegardées: {metadata_file}")
    
    if successful_files:
        print(f"\n🎉 Traitement terminé ! {len(successful_files)} fichiers GeoJSON créés.")
    else:
        print(f"\n😞 Aucun fichier n'a pu être traité.")

if __name__ == "__main__":
    main()
