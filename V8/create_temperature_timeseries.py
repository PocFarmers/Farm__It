#!/usr/bin/env python3
"""
Script pour créer une série temporelle de températures à partir des fichiers GeoJSON traités
"""

import json
import os
import glob
from datetime import datetime
from pathlib import Path

def extract_date_from_filename(filename):
    """Extrait la date du nom de fichier"""
    try:
        # Format: temperature_processed_2024-07-19.geojson
        if 'temperature_processed_' in filename:
            date_part = filename.split('temperature_processed_')[1].split('.geojson')[0]
            return datetime.strptime(date_part, "%Y-%m-%d")
    except:
        pass
    return None

def create_temperature_timeseries():
    """Crée une série temporelle de températures"""
    print("🌡️  CRÉATION DE LA SÉRIE TEMPORELLE DE TEMPÉRATURES")
    print("=" * 60)
    
    # Trouver tous les fichiers de température traités
    pattern = "data/outputs/temperature_processed_*.geojson"
    files = glob.glob(pattern)
    
    print(f"📁 {len(files)} fichiers de température trouvés")
    
    if not files:
        print("❌ Aucun fichier de température trouvé")
        return
    
    # Trier par date
    files_with_dates = []
    for file in files:
        date = extract_date_from_filename(file)
        if date:
            files_with_dates.append((date, file))
    
    files_with_dates.sort(key=lambda x: x[0])
    
    print(f"📅 Période: {files_with_dates[0][0].strftime('%Y-%m-%d')} à {files_with_dates[-1][0].strftime('%Y-%m-%d')}")
    
    # Créer la structure de données temporelles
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
    
    # Traiter chaque fichier
    for i, (date, file) in enumerate(files_with_dates, 1):
        print(f"📊 Traitement {i}/{len(files_with_dates)}: {date.strftime('%Y-%m-%d')}")
        
        try:
            with open(file, 'r') as f:
                data = json.load(f)
            
            # Ajouter la date à chaque feature
            for feature in data['features']:
                if 'properties' in feature:
                    feature['properties']['date'] = date.isoformat()
                    feature['properties']['date_str'] = date.strftime('%Y-%m-%d')
                    feature['properties']['day_of_year'] = date.timetuple().tm_yday
                    feature['properties']['year'] = date.year
                    feature['properties']['month'] = date.month
                    feature['properties']['day'] = date.day
                
                timeseries_data['features'].append(feature)
            
            print(f"   ✅ {len(data['features'])} features ajoutées")
            
        except Exception as e:
            print(f"   ❌ Erreur: {e}")
    
    # Sauvegarder la série temporelle
    output_file = "data/outputs/temperature_timeseries.geojson"
    print(f"\n💾 Sauvegarde de la série temporelle: {output_file}")
    
    with open(output_file, 'w') as f:
        json.dump(timeseries_data, f, indent=2)
    
    print(f"✅ Série temporelle créée avec {len(timeseries_data['features'])} features")
    
    # Copier vers le frontend
    frontend_file = "frontend/public/data/outputs/temperature_timeseries.geojson"
    if os.path.exists("frontend/public/data/outputs"):
        print(f"📋 Copie vers le frontend: {frontend_file}")
        import shutil
        shutil.copy2(output_file, frontend_file)
        print("✅ Fichier copié vers le frontend!")
    else:
        print("⚠️  Dossier frontend non trouvé")
    
    # Créer aussi un fichier de synthèse pour le frontend principal
    main_file = "frontend/public/data/outputs/tiled_from_raster.geojson"
    if os.path.exists("frontend/public/data/outputs"):
        # Utiliser le fichier le plus récent comme fichier principal
        latest_file = files_with_dates[-1][1]
        print(f"📋 Copie du fichier le plus récent vers: {main_file}")
        shutil.copy2(latest_file, main_file)
        print("✅ Fichier principal mis à jour!")
    
    return output_file

def main():
    create_temperature_timeseries()

if __name__ == "__main__":
    main()
