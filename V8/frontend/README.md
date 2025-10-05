# Frontend Vue.js - Visualisation Géospatiale

Frontend Vue.js pour la visualisation interactive de données géospatiales avec carte Leaflet et dashboard infographique.

## 🚀 Fonctionnalités

### Carte Interactive (75% écran)
- **Carte Leaflet** avec OpenStreetMap et imagerie satellite
- **Visualisation des tuiles** avec coloration basée sur les températures
- **Interactions** : zoom, déplacement, clic sur les tuiles
- **Popups informatifs** avec détails des températures
- **Contrôles de couches** pour basculer entre les vues

### Dashboard Infographique (25% écran)
- **Statistiques générales** : nombre de tuiles, température moyenne
- **Graphique de distribution** des températures (Chart.js)
- **Statistiques détaillées** : min, max, médiane, écart-type
- **Répartition par plages** de température
- **Informations de la tuile sélectionnée**
- **Contrôles de filtrage** par plage de température

## 🛠️ Installation

```bash
# Installation normale
npm install

# Si vous rencontrez des erreurs de dépendances
./clean_install.sh

# Démarrer le serveur de développement
npm run dev

# Build pour la production
npm run build
```

### 🔧 Résolution des problèmes

Si vous rencontrez des erreurs comme `No matching version found for vue-leaflet@^1.0.0` :

```bash
# Nettoyage complet
cd frontend
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

## 📁 Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── InteractiveMap.vue    # Carte Leaflet (75% écran)
│   │   └── Dashboard.vue         # Dashboard infographique (25% écran)
│   ├── services/
│   │   └── apiService.js         # Service API et calculs statistiques
│   ├── styles/
│   │   ├── variables.scss        # Variables SCSS
│   │   └── main.scss            # Styles globaux
│   ├── App.vue                  # Application principale
│   └── main.js                  # Point d'entrée
├── public/
│   └── data/outputs/            # Données GeoJSON
├── package.json
├── vite.config.js
└── README.md
```

## 🎨 Design

### Layout
- **Header** : Titre et contrôles
- **Main** : Carte (75%) + Dashboard (25%)
- **Responsive** : Adaptation mobile

### Couleurs
- **Températures** : Échelle bleu → vert → jaune → rouge
- **Interface** : Thème moderne avec ombres et transitions
- **Accessibilité** : Contraste élevé et tailles appropriées

## 🔧 Configuration

### Variables d'environnement
```bash
# Mode développement
NODE_ENV=development

# URL de l'API (optionnel)
VITE_API_URL=http://localhost:8000
```

### Données
Le frontend charge automatiquement les données depuis :
- **Développement** : `/public/data/outputs/tiled_from_raster.geojson`
- **Production** : API backend

## 📊 Fonctionnalités du Dashboard

### Statistiques
- **Nombre total de tuiles**
- **Température moyenne**
- **Plages min/max/médiane/écart-type**

### Visualisations
- **Graphique en barres** de la distribution
- **Répartition par plages** avec barres de progression
- **Informations détaillées** de la tuile sélectionnée

### Interactions
- **Clic sur les plages** pour filtrer la carte
- **Filtres de température** min/max
- **Actualisation** des statistiques

## 🗺️ Fonctionnalités de la Carte

### Couches
- **OpenStreetMap** : Vue standard
- **Imagerie satellite** : Vue satellite
- **Contrôles** pour basculer entre les vues

### Visualisation
- **Coloration dynamique** basée sur les températures
- **Échelle de couleurs** : bleu (froid) → rouge (chaud)
- **Transparence** pour voir les couches de fond

### Interactions
- **Zoom et déplacement** standard
- **Clic sur les tuiles** pour voir les détails
- **Popups informatifs** avec températures
- **Effets de survol** pour la navigation

## 🚀 Démarrage rapide

```bash
# 1. Installer les dépendances
npm install

# 2. Copier les données GeoJSON
cp ../data/outputs/tiled_from_raster.geojson public/data/outputs/

# 3. Démarrer le serveur de développement
npm run dev

# 4. Ouvrir http://localhost:3000
```

## 📱 Responsive Design

- **Desktop** : Layout 75% carte + 25% dashboard
- **Tablet** : Layout adaptatif
- **Mobile** : Layout vertical avec contrôles optimisés

## 🔗 Intégration Backend

Le frontend est conçu pour fonctionner avec le backend Python :
- **API REST** pour les données GeoJSON
- **WebSocket** pour les mises à jour en temps réel (optionnel)
- **CORS** configuré pour le développement

## 🎯 Utilisation

1. **Charger les données** : Le frontend charge automatiquement les données GeoJSON
2. **Explorer la carte** : Zoom, déplacement, clic sur les tuiles
3. **Analyser les données** : Dashboard avec statistiques et graphiques
4. **Filtrer** : Utiliser les contrôles pour filtrer par température
5. **Interagir** : Clic sur les plages pour centrer la carte
