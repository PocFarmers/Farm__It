#!/usr/bin/env python3
"""
Script utilitaire pour gérer les données d'entrée et de sortie.
"""

import sys
import shutil
from pathlib import Path
import argparse


def setup_directories():
    """Crée la structure de dossiers data/ si elle n'existe pas."""
    data_dir = Path("data")
    inputs_dir = data_dir / "inputs"
    outputs_dir = data_dir / "outputs"
    
    inputs_dir.mkdir(parents=True, exist_ok=True)
    outputs_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"✅ Dossiers créés:")
    print(f"   📁 {inputs_dir.absolute()}")
    print(f"   📁 {outputs_dir.absolute()}")


def add_input_file(file_path, rename=None):
    """Ajoute un fichier d'entrée au dossier data/inputs/."""
    file_path = Path(file_path)
    if not file_path.exists():
        print(f"❌ Fichier non trouvé: {file_path}")
        return False
    
    inputs_dir = Path("data/inputs")
    inputs_dir.mkdir(parents=True, exist_ok=True)
    
    if rename:
        dest_path = inputs_dir / rename
    else:
        dest_path = inputs_dir / file_path.name
    
    shutil.copy2(file_path, dest_path)
    print(f"✅ Fichier ajouté: {dest_path}")
    return True


def list_files():
    """Liste tous les fichiers dans data/inputs/ et data/outputs/."""
    inputs_dir = Path("data/inputs")
    outputs_dir = Path("data/outputs")
    
    print("📁 Fichiers d'entrée (data/inputs/):")
    if inputs_dir.exists():
        for file in inputs_dir.iterdir():
            if file.is_file() and not file.name.startswith('.'):
                size = file.stat().st_size / (1024*1024)  # MB
                print(f"   • {file.name} ({size:.1f} MB)")
    else:
        print("   (dossier vide)")
    
    print("\n📁 Fichiers de sortie (data/outputs/):")
    if outputs_dir.exists():
        for file in outputs_dir.iterdir():
            if file.is_file() and not file.name.startswith('.'):
                size = file.stat().st_size / (1024*1024)  # MB
                print(f"   • {file.name} ({size:.1f} MB)")
    else:
        print("   (dossier vide)")


def clean_outputs():
    """Nettoie le dossier data/outputs/."""
    outputs_dir = Path("data/outputs")
    if outputs_dir.exists():
        for file in outputs_dir.iterdir():
            if file.is_file() and not file.name.startswith('.'):
                file.unlink()
                print(f"🗑️  Supprimé: {file.name}")
        print("✅ Dossier outputs/ nettoyé")
    else:
        print("❌ Dossier outputs/ n'existe pas")


def main():
    parser = argparse.ArgumentParser(
        description="Gestionnaire de données pour le pipeline géospatial",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:
  python manage_data.py setup                    # Créer la structure de dossiers
  python manage_data.py add input.tif           # Ajouter un fichier d'entrée
  python manage_data.py add input.tif --rename "temperature.tif"  # Avec renommage
  python manage_data.py list                     # Lister tous les fichiers
  python manage_data.py clean                   # Nettoyer les sorties
        """
    )
    
    parser.add_argument(
        "action",
        choices=["setup", "add", "list", "clean"],
        help="Action à effectuer"
    )
    
    parser.add_argument(
        "file_path",
        nargs="?",
        help="Chemin vers le fichier à ajouter (pour l'action 'add')"
    )
    
    parser.add_argument(
        "--rename",
        help="Nouveau nom pour le fichier (pour l'action 'add')"
    )
    
    args = parser.parse_args()
    
    if args.action == "setup":
        setup_directories()
    
    elif args.action == "add":
        if not args.file_path:
            print("❌ Chemin du fichier requis pour l'action 'add'")
            sys.exit(1)
        add_input_file(args.file_path, args.rename)
    
    elif args.action == "list":
        list_files()
    
    elif args.action == "clean":
        clean_outputs()


if __name__ == "__main__":
    main()
