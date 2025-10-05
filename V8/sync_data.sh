#!/bin/bash

# Script de synchronisation des données entre backend et frontend

echo "🔄 Synchronisation des données..."
echo "================================="

# Vérifier que les fichiers existent
if [ ! -f "data/outputs/tiled_from_raster.geojson" ]; then
    echo "❌ Fichier GeoJSON non trouvé dans data/outputs/"
    exit 1
fi

# Traiter les températures si nécessaire
echo "🌡️  Vérification du traitement des températures..."
python3 process_temperatures_simple.py

if [ $? -eq 0 ]; then
    echo "✅ Données traitées avec succès"
else
    echo "❌ Erreur lors du traitement des données"
    exit 1
fi

# Vérifier que le frontend existe
if [ ! -d "frontend/public/data/outputs" ]; then
    echo "📁 Création du dossier frontend/public/data/outputs/"
    mkdir -p frontend/public/data/outputs/
fi

# Copier les données vers le frontend
echo "📋 Copie vers le frontend..."
cp data/outputs/tiled_from_raster_processed.geojson frontend/public/data/outputs/tiled_from_raster.geojson

if [ $? -eq 0 ]; then
    echo "✅ Données synchronisées vers le frontend"
    echo "🌐 Les données sont maintenant disponibles sur: http://localhost:3000/data/outputs/tiled_from_raster.geojson"
else
    echo "❌ Erreur lors de la copie vers le frontend"
    exit 1
fi

echo ""
echo "🎉 Synchronisation terminée !"
echo "💡 Vous pouvez maintenant actualiser votre navigateur pour voir les données traitées"
