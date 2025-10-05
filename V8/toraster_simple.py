#!/usr/bin/env python3
"""
Version simplifiée de toraster.py qui évite les problèmes NumPy/Shapely
Utilise rasterio et numpy directement pour créer des GeoJSON simples
"""

import sys
import json
import numpy as np
import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS

def create_simple_geojson_from_raster(input_file, output_file):
    """Crée un GeoJSON simple à partir d'un raster sans utiliser Shapely"""
    
    print(f"📁 Lecture du raster: {input_file}")
    
    try:
        with rasterio.open(input_file) as src:
            # Lire les données
            data = src.read(1)  # Premier band
            transform = src.transform
            crs = src.crs
            
            print(f"   📊 Dimensions: {data.shape}")
            print(f"   🌍 CRS: {crs}")
            print(f"   📈 Valeurs: min={data.min():.2f}, max={data.max():.2f}, mean={data.mean():.2f}")
            
            # Créer les features GeoJSON
            features = []
            height, width = data.shape
            
            # Créer une grille de points
            for row in range(0, height, 2):  # Échantillonnage tous les 2 pixels
                for col in range(0, width, 2):
                    if not np.isnan(data[row, col]) and data[row, col] != src.nodata and data[row, col] != -9999:
                        # Coordonnées du pixel
                        x, y = rasterio.transform.xy(transform, row, col)
                        
                        # Créer un point GeoJSON
                        feature = {
                            "type": "Feature",
                            "geometry": {
                                "type": "Point",
                                "coordinates": [x, y]
                            },
                            "properties": {
                                "raster_val": float(data[row, col]),
                                "row": int(row),
                                "col": int(col)
                            }
                        }
                        features.append(feature)
            
            # Créer le GeoJSON final
            geojson = {
                "type": "FeatureCollection",
                "features": features
            }
            
            print(f"   📍 {len(features)} points créés")
            
            # Sauvegarder
            with open(output_file, 'w') as f:
                json.dump(geojson, f, indent=2)
            
            print(f"   ✅ GeoJSON sauvegardé: {output_file}")
            return True
            
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        return False

def main():
    if len(sys.argv) != 3:
        print("Usage: python3 toraster_simple.py <input.tif> <output.geojson>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    print("🗺️  RASTERISATION SIMPLIFIÉE")
    print("=" * 40)
    
    success = create_simple_geojson_from_raster(input_file, output_file)
    
    if success:
        print("🎉 Rasterisation terminée avec succès!")
    else:
        print("❌ Échec de la rasterisation")
        sys.exit(1)

if __name__ == "__main__":
    main()
