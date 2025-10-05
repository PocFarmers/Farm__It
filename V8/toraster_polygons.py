#!/usr/bin/env python3
"""
Version améliorée qui crée des polygones carrés au lieu de points
pour afficher des cases/parcelles visibles sur la carte
"""

import sys
import json
import numpy as np
import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS

def create_polygon_geojson_from_raster(input_file, output_file):
    """Crée un GeoJSON avec des polygones carrés à partir d'un raster"""
    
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
            
            # Obtenir les limites géographiques du raster
            bounds = src.bounds
            print(f"   🗺️  Limites: {bounds}")
            
            # Créer les features GeoJSON
            features = []
            height, width = data.shape
            
            # Calculer la taille d'un pixel en coordonnées géographiques
            pixel_size_x = abs(transform[0])  # Résolution X
            pixel_size_y = abs(transform[4])  # Résolution Y
            
            print(f"   📏 Taille pixel: {pixel_size_x:.6f} x {pixel_size_y:.6f}")
            
            # Créer une grille de polygones carrés qui couvre exactement la zone du raster
            for row in range(0, height, 1):  # Tous les pixels pour une couverture complète
                for col in range(0, width, 1):
                    if not np.isnan(data[row, col]) and data[row, col] != src.nodata and data[row, col] != -9999:
                        # Coordonnées du coin supérieur gauche du pixel
                        left, top = rasterio.transform.xy(transform, row, col, offset='ul')
                        right, bottom = rasterio.transform.xy(transform, row + 1, col + 1, offset='ul')
                        
                        # Créer un polygone carré pour ce pixel
                        coordinates = [
                            [
                                [left, bottom],   # Coin bas-gauche
                                [right, bottom],  # Coin bas-droit
                                [right, top],     # Coin haut-droit
                                [left, top],      # Coin haut-gauche
                                [left, bottom]    # Fermer le polygone
                            ]
                        ]
                        
                        # Créer un polygone GeoJSON
                        feature = {
                            "type": "Feature",
                            "geometry": {
                                "type": "Polygon",
                                "coordinates": coordinates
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
            
            print(f"   📍 {len(features)} polygones créés")
            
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
        print("Usage: python3 toraster_polygons.py <input.tif> <output.geojson>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    print("🗺️  RASTERISATION AVEC POLYGONES")
    print("=" * 40)
    
    success = create_polygon_geojson_from_raster(input_file, output_file)
    
    if success:
        print("🎉 Rasterisation terminée avec succès!")
    else:
        print("❌ Échec de la rasterisation")
        sys.exit(1)

if __name__ == "__main__":
    main()
