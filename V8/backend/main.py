#!/usr/bin/env python3
"""
Script principal pour le traitement des données géospatiales.
Combine la reprojection et la rasterisation en un seul pipeline.
"""

import sys
import argparse
from pathlib import Path
from utils import process_raster_pipeline


def main():
    parser = argparse.ArgumentParser(
        description="Pipeline de traitement géospatial : reprojection + rasterisation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:
  python main.py data/inputs/SPL3SMP_E.006_Soil_Moisture_Retrieval_Data_AM_surface_temperature_doy2024220000000_aid0001.tif
  python main.py data/inputs/input.tif --aoi data/inputs/aoi.geojson --output-dir data/outputs
  python main.py data/inputs/input.tif --convert-from kelvin --convert-to celsius --min-temp -30 --max-temp 50
  python main.py data/inputs/input.tif --no-temp-processing  # Désactiver le traitement des températures
        """
    )
    
    parser.add_argument(
        "input_raster",
        help="Chemin vers le fichier raster d'entrée (ex: SPL3SMP_E.006_Soil_Moisture_Retrieval_Data_AM_surface_temperature_doy2024220000000_aid0001.tif)"
    )
    
    parser.add_argument(
        "--aoi",
        default="data/inputs/farmit_kinshasa_brazzaville_bean.geojson",
        help="Chemin vers le fichier GeoJSON de la zone d'intérêt (défaut: data/inputs/farmit_kinshasa_brazzaville_bean.geojson)"
    )
    
    parser.add_argument(
        "--output-dir",
        default="data/outputs",
        help="Dossier de sortie pour les fichiers générés (défaut: data/outputs)"
    )
    
    parser.add_argument(
        "--output-geojson",
        help="Nom du fichier GeoJSON de sortie (défaut: tiled_from_raster.geojson)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Mode verbeux"
    )
    
    # Options de traitement des températures
    parser.add_argument(
        "--no-temp-processing",
        action="store_true",
        help="Désactiver le traitement des températures"
    )
    
    parser.add_argument(
        "--convert-from",
        default="kelvin",
        choices=["kelvin", "celsius", "fahrenheit"],
        help="Unité d'origine des températures (défaut: kelvin)"
    )
    
    parser.add_argument(
        "--convert-to",
        default="celsius",
        choices=["kelvin", "celsius", "fahrenheit"],
        help="Unité de destination des températures (défaut: celsius)"
    )
    
    parser.add_argument(
        "--min-temp",
        type=float,
        default=-50,
        help="Température minimale acceptable (défaut: -50)"
    )
    
    parser.add_argument(
        "--max-temp",
        type=float,
        default=60,
        help="Température maximale acceptable (défaut: 60)"
    )
    
    args = parser.parse_args()
    
    # Vérification des fichiers d'entrée
    input_raster = Path(args.input_raster)
    aoi_file = Path(args.aoi)
    
    if not input_raster.exists():
        print(f"❌ Erreur: Fichier raster introuvable: {input_raster}")
        sys.exit(1)
    
    if not aoi_file.exists():
        print(f"❌ Erreur: Fichier AOI introuvable: {aoi_file}")
        sys.exit(1)
    
    if args.verbose:
        print(f"📁 Fichier raster: {input_raster}")
        print(f"📁 Fichier AOI: {aoi_file}")
        if args.output_dir:
            print(f"📁 Dossier de sortie: {args.output_dir}")
    
    try:
        # Exécution du pipeline
        print("🚀 Démarrage du pipeline de traitement...")
        results = process_raster_pipeline(
            input_raster_path=input_raster,
            aoi_path=aoi_file,
            output_dir=args.output_dir,
            process_temperatures=not args.no_temp_processing,
            convert_from=args.convert_from,
            convert_to=args.convert_to,
            min_temp=args.min_temp,
            max_temp=args.max_temp
        )
        
        # Renommer le fichier GeoJSON si spécifié
        if args.output_geojson:
            geojson_path = Path(results["output_geojson"])
            new_geojson_path = Path(results["output_dir"]) / args.output_geojson
            geojson_path.rename(new_geojson_path)
            results["output_geojson"] = str(new_geojson_path)
        
        print("\n✅ Pipeline terminé avec succès!")
        print(f"📊 Raster reprojeté: {results['reprojected_raster']}")
        print(f"🗺️  GeoJSON généré: {results['output_geojson']}")
        
        if args.verbose:
            print(f"\n📋 Résumé complet:")
            for key, value in results.items():
                print(f"  {key}: {value}")
        
    except Exception as e:
        print(f"❌ Erreur lors du traitement: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
