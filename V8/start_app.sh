#!/bin/bash

# Script de démarrage pour l'application géospatiale complète

echo "🚀 Démarrage de l'application géospatiale..."
echo "=============================================="

# Vérifier que nous sommes dans le bon répertoire
if [ ! -f "backend/main.py" ] || [ ! -f "frontend/package.json" ]; then
    echo "❌ Erreur: Veuillez exécuter ce script depuis le répertoire racine du projet"
    exit 1
fi

# Fonction pour vérifier si un port est libre
check_port() {
    local port=$1
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "⚠️  Port $port déjà utilisé"
        return 1
    fi
    return 0
}

# Vérifier les ports
echo "🔍 Vérification des ports..."
if ! check_port 3000; then
    echo "❌ Port 3000 (frontend) déjà utilisé"
    exit 1
fi

# Synchroniser les données
echo "📁 Synchronisation des données..."
if [ -f "data/outputs/tiled_from_raster.geojson" ]; then
    ./sync_data.sh
    echo "✅ Données synchronisées"
else
    echo "⚠️  Fichier GeoJSON non trouvé, création d'un fichier vide"
    mkdir -p frontend/public/data/outputs/
    echo '{"type": "FeatureCollection", "features": []}' > frontend/public/data/outputs/tiled_from_raster.geojson
fi

# Vérifier Node.js et npm
echo "🔍 Vérification de Node.js..."
if ! command -v node &> /dev/null; then
    echo "❌ Node.js non installé. Veuillez installer Node.js"
    exit 1
fi

if ! command -v npm &> /dev/null; then
    echo "❌ npm non installé. Veuillez installer npm"
    exit 1
fi

# Installer les dépendances du frontend
echo "📦 Installation des dépendances du frontend..."
cd frontend

# Nettoyer le cache npm si nécessaire
if [ -f "package-lock.json" ]; then
    echo "🧹 Nettoyage du cache npm..."
    rm -rf node_modules package-lock.json
fi

echo "Installing dependencies..."
npm install
if [ $? -ne 0 ]; then
    echo "❌ Erreur lors de l'installation des dépendances"
    echo "💡 Essayez de nettoyer le cache: rm -rf node_modules package-lock.json && npm install"
    exit 1
fi

# Démarrer le serveur de développement
echo "🌐 Démarrage du serveur de développement..."
echo "=============================================="
echo "📍 Frontend: http://localhost:3000"
echo "📍 Données: http://localhost:3000/data/outputs/tiled_from_raster.geojson"
echo "=============================================="
echo "💡 Pour arrêter le serveur, appuyez sur Ctrl+C"
echo ""

# Démarrer le serveur
npm run dev
