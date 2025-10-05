# 🗺️ Carte avec Bbox Fixe [15.3, -4.4, 15.6, -4.0]

## ✅ Modifications apportées

### 1. **Bbox fixe définie** (`InteractiveMap.vue`)

#### Bbox exacte des données GeoJSON
```javascript
const bbox = [15.3, -4.4, 15.6, -4.0] // [minLon, minLat, maxLon, maxLat]
const bounds = L.latLngBounds(
  L.latLng(bbox[1], bbox[0]), // SW corner (minLat, minLon)
  L.latLng(bbox[3], bbox[2])  // NE corner (maxLat, maxLon)
)
```

#### Initialisation de la carte
- **Centre** : `bounds.getCenter()` - Centre sur la bbox
- **Vue** : `map.fitBounds(bounds, { padding: [0, 0] })` - Ajuste à la bbox exacte
- **Limites** : `map.setMaxBounds(bounds)` - Verrouille sur la bbox

### 2. **Maintien de la bbox fixe**

#### Méthode `updateMapData()`
- **Bbox constante** : Toujours [15.3, -4.4, 15.6, -4.0]
- **Ajustement** : `map.fitBounds(bounds, { padding: [0, 0] })`
- **Verrouillage** : `map.setMaxBounds(bounds)`

#### Méthode `loadCurrentDateData()`
- **Bbox maintenue** : Même bbox lors du changement de date
- **Cohérence** : Vue identique pour toutes les dates

### 3. **Layout adaptatif** (`App.vue`)

#### CSS modifié
```scss
.map-container {
  flex: 0 0 auto;        /* Taille automatique basée sur le contenu */
  min-width: 400px;      /* Largeur minimale pour la carte */
  max-width: 70%;        /* Largeur maximale pour laisser de l'espace au dashboard */
}

.dashboard-container {
  flex: 1;               /* Prend tout l'espace restant */
  min-width: 300px;      /* Largeur minimale pour le dashboard */
}
```

## 🎯 Comportement

### **Carte** :
- **Bbox fixe** : Toujours [15.3, -4.4, 15.6, -4.0]
- **Taille adaptative** : S'ajuste automatiquement à la bbox
- **Navigation verrouillée** : Impossible de sortir de la zone
- **Cohérence** : Même vue pour toutes les dates

### **Dashboard** :
- **Espace restant** : Prend tout l'espace non utilisé par la carte
- **Largeur minimale** : 300px pour assurer la lisibilité
- **Responsive** : S'adapte à la taille de la carte

### **Layout** :
- **Carte** : Taille basée sur la bbox (400px min, 70% max)
- **Dashboard** : Prend l'espace restant
- **Responsive** : S'adapte aux différentes tailles d'écran

## 🔧 Fonctionnement technique

### **Initialisation** :
1. **Définition bbox** : [15.3, -4.4, 15.6, -4.0]
2. **Création bounds** : `L.latLngBounds()` avec les coins SW et NE
3. **Centre** : `bounds.getCenter()` pour centrer sur la bbox
4. **Ajustement** : `map.fitBounds(bounds, { padding: [0, 0] })`
5. **Verrouillage** : `map.setMaxBounds(bounds)`

### **Maintien** :
1. **Bbox constante** : Même bbox pour toutes les dates
2. **Ajustement** : `map.fitBounds(bounds, { padding: [0, 0] })`
3. **Verrouillage** : `map.setMaxBounds(bounds)`
4. **Navigation désactivée** : Tous les contrôles désactivés

## 🎉 Avantages

1. **Précision** : Carte toujours centrée sur la zone exacte des données
2. **Cohérence** : Vue identique pour toutes les dates
3. **Efficacité** : Taille adaptée à la bbox, pas de gaspillage d'espace
4. **Flexibilité** : Dashboard s'adapte à la taille de la carte
5. **Navigation** : Impossible de se perdre en dehors de la zone

## 📊 Résultat

- **Bbox fixe** : [15.3, -4.4, 15.6, -4.0] - Zone exacte des données GeoJSON
- **Taille adaptative** : Carte s'ajuste à la bbox, dashboard prend le reste
- **Navigation verrouillée** : Impossible de sortir de la zone
- **Cohérence temporelle** : Même vue pour toutes les dates

---

**La carte occupe maintenant exactement la bbox des données avec une taille adaptative !** 🌱
