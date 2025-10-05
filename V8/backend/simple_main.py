#!/usr/bin/env python3
"""
Script principal simplifié pour éviter les problèmes de compatibilité NumPy.
"""

import sys
import argparse
from pathlib import Path
from simple_utils import process_raster_pipeline_simple


def main():
    parser = argparse.ArgumentParser(
        description="Pipeline simplifié de traitement géospatial : reprojection + rasterisation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:
  python simple_main.py SPL3SMP_E.006_Soil_Moisture_Retrieval_Data_AM_surface_temperature_doy2024220000000_aid0001.tif
  python simple_main.py input.tif --aoi aoi.geojson --output-dir ./results
        """
    )
    
    parser.add_argument(
        "input_raster",
        help="Chemin vers le fichier raster d'entrée"
    )
    
    parser.add_argument(
        "--aoi",
        default="farmit_kinshasa_brazzaville_bean.geojson",
        help="Chemin vers le fichier GeoJSON de la zone d'intérêt"
    )
    
    parser.add_argument(
        "--output-dir",
        help="Dossier de sortie pour les fichiers générés"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Mode verbeux"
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
        results = process_raster_pipeline_simple(
            input_raster_path=input_raster,
            aoi_path=aoi_file,
            output_dir=args.output_dir
        )
        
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
