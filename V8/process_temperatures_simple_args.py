#!/usr/bin/env python3
"""
Script simplifié pour traiter les températures dans le GeoJSON sans dépendances géospatiales
Version avec arguments en ligne de commande
"""

import json
import numpy as np
import argparse
from pathlib import Path

def clean_temperature_data(values, min_temp=-50, max_temp=60, replace_with_mean=True):
    """
    Nettoie les données de température en éliminant les valeurs aberrantes.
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
            print(f"   • Valeurs aberrantes conservées")
    
    return values.tolist()

def convert_temperature_units(values, from_unit='kelvin', to_unit='celsius'):
    """
    Convertit les températures d'une unité à une autre.
    """
    values = np.array(values, dtype=float)
    
    if from_unit.lower() == 'kelvin' and to_unit.lower() == 'celsius':
        converted = values - 273.15
        print(f"📊 Conversion des températures: {from_unit} → {to_unit}")
        print(f"   • Plage originale: {values.min():.2f} à {values.max():.2f} {from_unit}")
        print(f"   • Plage convertie: {converted.min():.2f} à {converted.max():.2f} {to_unit}")
        return converted.tolist()
    elif from_unit.lower() == 'celsius' and to_unit.lower() == 'kelvin':
        converted = values + 273.15
        print(f"📊 Conversion des températures: {from_unit} → {to_unit}")
        print(f"   • Plage originale: {values.min():.2f} à {values.max():.2f} {from_unit}")
        print(f"   • Plage convertie: {converted.min():.2f} à {converted.max():.2f} {to_unit}")
        return converted.tolist()
    else:
        print(f"⚠️  Conversion {from_unit} → {to_unit} non supportée")
        return values.tolist()

def process_temperature_pipeline(values, convert_from='kelvin', convert_to='celsius', 
                               min_temp=-50, max_temp=60, replace_with_mean=True):
    """
    Pipeline complet de traitement des températures.
    """
    print("🌡️  Démarrage du pipeline de traitement des températures...")
    
    # 1. Conversion d'unités
    if convert_from != convert_to:
        values = convert_temperature_units(values, convert_from, convert_to)
    
    # 2. Nettoyage des données
    values = clean_temperature_data(values, min_temp, max_temp, replace_with_mean)
    
    print("✅ Pipeline de traitement des températures terminé!")
    return values

def process_geojson_temperatures(input_file, output_file, convert_from='kelvin', convert_to='celsius'):
    """
    Traite les températures dans un fichier GeoJSON.
    """
    print(f"📁 Chargement du fichier: {input_file}")
    
    # Charger le GeoJSON
    with open(input_file, 'r') as f:
        geojson_data = json.load(f)
    
    print(f"📊 Nombre de features: {len(geojson_data['features'])}")
    
    # Extraire les valeurs de température
    temp_values = []
    for feature in geojson_data['features']:
        if 'properties' in feature and 'raster_val' in feature['properties']:
            temp_values.append(feature['properties']['raster_val'])
    
    print(f"🌡️  Valeurs de température trouvées: {len(temp_values)}")
    if temp_values:
        print(f"   • Min: {min(temp_values):.2f}")
        print(f"   • Max: {max(temp_values):.2f}")
        print(f"   • Moyenne: {np.mean(temp_values):.2f}")
    
    print(f"\n🔄 Traitement des températures...")
    
    # Appliquer le pipeline de traitement
    processed_temps = process_temperature_pipeline(
        temp_values, 
        convert_from=convert_from, 
        convert_to=convert_to
    )
    
    # Mettre à jour les features avec les nouvelles valeurs
    temp_idx = 0
    for feature in geojson_data['features']:
        if 'properties' in feature and 'raster_val' in feature['properties']:
            feature['properties']['raster_val'] = processed_temps[temp_idx]
            temp_idx += 1
    
    # Sauvegarder le GeoJSON traité
    print(f"💾 Sauvegarde vers: {output_file}")
    with open(output_file, 'w') as f:
        json.dump(geojson_data, f, indent=2)
    
    print("✅ Traitement terminé!")
    
    # Statistiques finales
    final_temps = [f['properties']['raster_val'] for f in geojson_data['features'] 
                   if f.get('properties', {}).get('raster_val') is not None]
    print(f"\n📈 Statistiques finales:")
    print(f"   • Min: {min(final_temps):.2f}°C")
    print(f"   • Max: {max(final_temps):.2f}°C")
    print(f"   • Moyenne: {np.mean(final_temps):.2f}°C")

def main():
    parser = argparse.ArgumentParser(description='Traite les températures dans un fichier GeoJSON')
    parser.add_argument('--input', required=True, help='Fichier GeoJSON d\'entrée')
    parser.add_argument('--output', required=True, help='Fichier GeoJSON de sortie')
    parser.add_argument('--convert-from', default='kelvin', choices=['kelvin', 'celsius'], 
                       help='Unité de température d\'entrée')
    parser.add_argument('--convert-to', default='celsius', choices=['kelvin', 'celsius'], 
                       help='Unité de température de sortie')
    
    args = parser.parse_args()
    
    input_file = Path(args.input)
    output_file = Path(args.output)
    
    if not input_file.exists():
        print(f"❌ Fichier d'entrée non trouvé: {input_file}")
        exit(1)
    
    # Créer le dossier de sortie si nécessaire
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Traiter les données
    process_geojson_temperatures(input_file, output_file, args.convert_from, args.convert_to)

if __name__ == "__main__":
    main()
