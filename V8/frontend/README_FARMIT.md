# FarmIt - Jeu Éducatif Agriculture Durable

Frontend Vue.js pour FarmIt, un jeu éducatif interactif sur l'agriculture durable avec visualisation des données de température du sol.

## 🌱 À propos de FarmIt

FarmIt est un jeu éducatif qui permet aux utilisateurs d'explorer et d'analyser les données de température du sol pour comprendre l'agriculture durable. L'application combine une carte interactive avec un dashboard analytique pour offrir une expérience d'apprentissage immersive.

## 🎨 Design et Thème

### Palette de Couleurs Agricoles
- **Vert Nature** (#22c55e) : Couleur principale
- **Vert Lime** (#84cc16) : Couleur secondaire  
- **Vert Forêt** (#16a34a) : Succès/validation
- **Bleu Ciel** (#0ea5e9) : Informations
- **Orange** (#f59e0b) : Avertissements
- **Rouge Terre** (#dc2626) : Erreurs

### Échelle de Températures
- **Froid** (#0ea5e9) : Bleu ciel
- **Frais** (#22d3ee) : Cyan clair
- **Optimal** (#22c55e) : Vert nature (température idéale)
- **Chaud** (#f59e0b) : Orange
- **Très Chaud** (#dc2626) : Rouge terre

## 🚀 Fonctionnalités

### Carte Interactive (75% écran)
- **Visualisation des parcelles** avec coloration basée sur les températures
- **Interactions** : zoom, déplacement, clic sur les parcelles
- **Popups informatifs** avec détails des températures du sol
- **Contrôles de couches** (carte/satellite)

### Dashboard Agricole (25% écran)
- **Statistiques générales** : nombre de parcelles, température moyenne du sol
- **Graphique de distribution** des températures
- **Analyse du sol** : min, max, médiane, écart-type
- **Zones de température** avec répartition par plages
- **Informations de la parcelle sélectionnée**
- **Filtres de température** pour l'analyse

## 🛠️ Installation

```bash
# Installation des dépendances
npm install

# Démarrage du serveur de développement
npm run dev

# Build pour la production
npm run build
```

## 📁 Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── InteractiveMap.vue    # Carte des parcelles
│   │   └── Dashboard.vue         # Dashboard agricole
│   ├── services/
│   │   └── apiService.js         # Service API
│   ├── styles/
│   │   ├── variables.scss        # Variables SCSS agricoles
│   │   └── main.scss            # Styles globaux
│   ├── App.vue                  # Application principale
│   └── main.js                  # Point d'entrée
├── public/
│   └── data/outputs/            # Données GeoJSON des parcelles
└── package.json                # Dépendances
```

## 🎯 Utilisation Éducative

### Pour les Éducateurs
- **Visualisation interactive** des données de température
- **Analyse comparative** entre différentes zones
- **Compréhension** de l'impact de la température sur l'agriculture
- **Outils d'analyse** pour l'enseignement

### Pour les Étudiants
- **Exploration visuelle** des données agricoles
- **Apprentissage interactif** sur l'agriculture durable
- **Analyse de données** en temps réel
- **Compréhension** des variations de température

## 🌍 Contexte Agricole

### Températures du Sol
- **Optimales** : 20-25°C pour la plupart des cultures
- **Froides** : < 15°C (croissance ralentie)
- **Chaudes** : > 30°C (stress thermique)

### Zones de Culture
- **Parcelles individuelles** pour l'analyse détaillée
- **Variations spatiales** des températures
- **Impact sur la croissance** des plantes

## 🔧 Configuration

### Variables d'environnement
```bash
# Mode développement
NODE_ENV=development

# URL de l'API
VITE_API_URL=http://localhost:8000
```

### Personnalisation
- **Couleurs** : Modifier `src/styles/variables.scss`
- **Contenu** : Adapter les textes dans les composants
- **Données** : Configurer les sources dans `apiService.js`

## 📱 Responsive Design

- **Desktop** : Layout 75% carte + 25% dashboard
- **Tablet** : Layout adaptatif
- **Mobile** : Layout vertical avec contrôles optimisés

## 🎨 Thème Visuel

### Éléments de Design
- **Icônes agricoles** : tracteur, semis, thermomètre
- **Couleurs naturelles** : verts, bleus ciel, oranges terre
- **Typographie claire** : Segoe UI pour la lisibilité
- **Espacement généreux** : pour l'accessibilité

### Accessibilité
- **Contraste élevé** entre texte et fond
- **Tailles de police** appropriées
- **Navigation clavier** supportée
- **Couleurs sémantiques** pour les données

## 🚀 Démarrage Rapide

```bash
# 1. Installer les dépendances
npm install

# 2. Démarrer le serveur
npm run dev

# 3. Ouvrir http://localhost:3000
```

## 📊 Données

L'application charge automatiquement les données depuis :
- **Développement** : `/public/data/outputs/tiled_from_raster.geojson`
- **Production** : API backend

## 🎓 Objectifs Éducatifs

1. **Compréhension** des variations de température du sol
2. **Analyse** de l'impact sur l'agriculture
3. **Visualisation** des données géospatiales
4. **Apprentissage** de l'agriculture durable
5. **Développement** de compétences analytiques

---

**FarmIt** - Cultivons l'avenir de l'agriculture durable ! 🌱
