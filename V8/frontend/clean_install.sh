#!/bin/bash

# Script de nettoyage et réinstallation des dépendances

echo "🧹 Nettoyage complet du frontend..."
echo "=================================="

# Supprimer les dossiers et fichiers de cache
echo "🗑️  Suppression des fichiers de cache..."
rm -rf node_modules
rm -rf package-lock.json
rm -rf .npm
rm -rf dist

# Nettoyer le cache npm global
echo "🌐 Nettoyage du cache npm global..."
npm cache clean --force

# Réinstaller les dépendances
echo "📦 Réinstallation des dépendances..."
npm install

if [ $? -eq 0 ]; then
    echo "✅ Installation réussie !"
    echo "🚀 Vous pouvez maintenant lancer: npm run dev"
else
    echo "❌ Erreur lors de l'installation"
    echo "💡 Essayez de mettre à jour npm: npm install -g npm@latest"
    exit 1
fi
