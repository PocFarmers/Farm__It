<template>
  <div id="app">
    <header class="app-header">
      <div class="header-content">
        <h1><i class="fas fa-seedling"></i> FarmIt</h1>
        <div class="header-controls">
          <button @click="toggleFullscreen" class="btn btn-secondary">
            <i class="fas fa-expand"></i>
          </button>
          <button @click="refreshData" class="btn btn-primary" :disabled="loading">
            <i class="fas fa-sync-alt" :class="{ 'fa-spin': loading }"></i>
            Actualiser
          </button>
        </div>
      </div>
    </header>

    <main class="app-main">
      <div class="map-container">
        <InteractiveMap 
          :geojson-data="geojsonData"
          :loading="loading"
          @feature-click="onFeatureClick"
          @map-ready="onMapReady"
        />
      </div>
      
      <div class="dashboard-container">
        <Dashboard 
          :geojson-data="geojsonData"
          :selected-feature="selectedFeature"
          :loading="loading"
          @feature-select="onFeatureSelect"
        />
      </div>
    </main>

    <div v-if="error" class="error-banner">
      <i class="fas fa-exclamation-triangle"></i>
      {{ error }}
      <button @click="error = null" class="close-btn">
        <i class="fas fa-times"></i>
      </button>
    </div>
  </div>
</template>

<script>
import InteractiveMap from './components/InteractiveMap.vue'
import Dashboard from './components/Dashboard.vue'
import { loadGeoJSONData } from './services/apiService'

export default {
  name: 'App',
  components: {
    InteractiveMap,
    Dashboard
  },
  data() {
    return {
      geojsonData: null,
      selectedFeature: null,
      loading: false,
      error: null,
      mapInstance: null
    }
  },
  async mounted() {
    await this.loadData()
  },
  methods: {
    async loadData() {
      this.loading = true
      this.error = null
      
      try {
        this.geojsonData = await loadGeoJSONData()
        console.log('Données GeoJSON chargées:', this.geojsonData)
      } catch (err) {
        this.error = `Erreur lors du chargement des données: ${err.message}`
        console.error('Erreur:', err)
      } finally {
        this.loading = false
      }
    },
    
    async refreshData() {
      await this.loadData()
    },
    
    onFeatureClick(feature) {
      this.selectedFeature = feature
      console.log('Feature sélectionnée:', feature)
    },
    
    onFeatureSelect(feature) {
      this.selectedFeature = feature
      if (this.mapInstance) {
        // Centrer la carte sur la feature sélectionnée
        this.mapInstance.fitBounds(feature.geometry.coordinates)
      }
    },
    
    onMapReady(map) {
      this.mapInstance = map
    },
    
    toggleFullscreen() {
      if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen()
      } else {
        document.exitFullscreen()
      }
    }
  }
}
</script>

<style lang="scss">
@use 'sass:color';
@import './styles/variables.scss';

#app {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: $bg-primary;
}

.app-header {
  background: $header-bg;
  color: $text-primary;
  padding: 1rem 2rem;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  z-index: 1000;
  
  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    max-width: 100%;
  }
  
  h1 {
    font-size: 1.5rem;
    font-weight: 600;
    
    i {
      margin-right: 0.5rem;
      color: $primary-color;
    }
  }
  
  .header-controls {
    display: flex;
    gap: 1rem;
  }
}

.app-main {
  flex: 1;
  display: flex;
  height: calc(100vh - 80px);
}

.map-container {
  flex: 0 0 auto; /* Taille automatique basée sur le contenu */
  position: relative;
  z-index: 1; /* Carte en arrière-plan */
  min-width: 400px; /* Largeur minimale pour la carte */
  max-width: 70%; /* Largeur maximale pour laisser de l'espace au dashboard */
}

.dashboard-container {
  flex: 1; /* Prend tout l'espace restant */
  background: $bg-secondary;
  border-left: 3px solid $primary-color; /* Bordure plus visible */
  overflow-y: auto;
  position: relative;
  z-index: 10; /* S'assurer que le dashboard reste au-dessus */
  box-shadow: -2px 0 10px rgba(0, 0, 0, 0.1); /* Ombre pour séparer visuellement */
  min-width: 300px; /* Largeur minimale pour le dashboard */
}

.error-banner {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  background: $error-color;
  color: white;
  padding: 1rem 2rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  z-index: 2000;
  
  .close-btn {
    background: none;
    border: none;
    color: white;
    cursor: pointer;
    padding: 0.25rem;
    
    &:hover {
      background: rgba(255,255,255,0.2);
      border-radius: 4px;
    }
  }
}

.btn {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.2s ease;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
  
  &.btn-primary {
    background: $primary-color;
    color: white;
    
    &:hover:not(:disabled) {
      background: darken($primary-color, 10%);
    }
  }
  
  &.btn-secondary {
    background: $bg-secondary;
    color: $text-primary;
    border: 1px solid $border-color;
    
    &:hover:not(:disabled) {
      background: $bg-hover;
    }
  }
}

// Responsive design
@media (max-width: 768px) {
  .app-main {
    flex-direction: column;
    height: calc(100vh - 120px); /* Ajuster pour le header plus grand */
  }
  
  .map-container {
    flex: 0 0 60%;
    min-height: 300px; /* Hauteur minimale pour la carte */
  }
  
  .dashboard-container {
    flex: 0 0 40%;
    max-height: 40vh; /* Limiter la hauteur du dashboard */
    overflow-y: auto;
  }
  
  .header-content {
    flex-direction: column;
    gap: 1rem;
    align-items: flex-start;
  }
}

@media (max-width: 480px) {
  .app-main {
    height: calc(100vh - 140px);
  }
  
  .map-container {
    flex: 0 0 50%;
    min-height: 250px;
  }
  
  .dashboard-container {
    flex: 0 0 50%;
    max-height: 50vh;
  }
}
</style>
