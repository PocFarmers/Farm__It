<template>
  <div class="interactive-map">
    <div v-if="loading" class="map-loading">
      <div class="loading-content">
        <div class="loading-spinner"></div>
        <p>Chargement de la carte...</p>
      </div>
    </div>
    
    <div 
      ref="mapContainer" 
      class="map-container"
      :class="{ 'map-loading': loading }"
    ></div>
    
    
    <!-- Navigation temporelle -->
    <div class="temporal-navigation">
      <div class="temporal-info">
        <div class="current-date">
          <i class="fas fa-calendar-alt"></i>
          <span>{{ formatDate(currentDate) }}</span>
        </div>
        <div class="temporal-progress">
          <span>{{ currentDateIndex + 1 }} / {{ totalDates }}</span>
        </div>
      </div>
      <button 
        @click="nextDate" 
        class="next-date-btn"
        :disabled="!hasNextDate"
        :class="{ disabled: !hasNextDate }"
      >
        <i class="fas fa-forward"></i>
        Fin de tour
      </button>
    </div>
    
    <div v-if="selectedFeature" class="feature-info">
      <div class="feature-header">
        <h4>Informations de la parcelle</h4>
        <button @click="closeFeatureInfo" class="close-btn">
          <i class="fas fa-times"></i>
        </button>
      </div>
      <div class="feature-details">
        <div class="detail-item">
          <span class="label">Ligne:</span>
          <span class="value">{{ selectedFeature.properties.row }}</span>
        </div>
        <div class="detail-item">
          <span class="label">Colonne:</span>
          <span class="value">{{ selectedFeature.properties.col }}</span>
        </div>
        <div class="detail-item">
          <span class="label">Température du sol:</span>
          <span class="value temperature">
            {{ selectedFeature.properties.raster_val?.toFixed(2) }}°C
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { loadTimeSeriesData, extractUniqueDates, filterByDate } from '../services/apiService'

export default {
  name: 'InteractiveMap',
  props: {
    geojsonData: {
      type: Object,
      default: null
    },
    loading: {
      type: Boolean,
      default: false
    }
  },
  emits: ['feature-click', 'map-ready', 'date-changed'],
  data() {
    return {
      map: null,
      geojsonLayer: null,
      areaLayer: null, // Couche MultiPolygon de la zone
      selectedFeature: null,
      temperatureStats: null,
      // Navigation temporelle
      timeSeriesData: null,
      availableDates: [],
      currentDateIndex: 0,
      currentDate: null
    }
  },
  watch: {
    geojsonData: {
      handler(newData) {
        if (newData && this.map) {
          this.updateMapData(newData)
        }
      },
      immediate: true
    }
  },
  computed: {
    totalDates() {
      return this.availableDates.length
    },
    hasNextDate() {
      return this.currentDateIndex < this.totalDates - 1
    }
  },
  async mounted() {
    await this.loadTimeSeriesData()
    this.initMap()
    // Écouter les changements de taille de fenêtre
    window.addEventListener('resize', this.handleResize)
  },
  beforeUnmount() {
    if (this.map) {
      this.map.remove()
    }
    // Nettoyer l'écouteur d'événement
    window.removeEventListener('resize', this.handleResize)
  },
  methods: {
    initMap() {
      // Configuration de Leaflet pour éviter les erreurs d'icônes
      delete L.Icon.Default.prototype._getIconUrl
      L.Icon.Default.mergeOptions({
        iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
        iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
        shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
      })

      // Créer la carte avec navigation désactivée
      this.map = L.map(this.$refs.mapContainer, {
        center: [-4.2, 15.45], // Centre temporaire, sera ajusté selon les données
        zoom: 12,
        zoomControl: false, // Désactiver le contrôle de zoom
        dragging: false, // Désactiver le déplacement par glisser-déposer
        touchZoom: false, // Désactiver le zoom tactile
        doubleClickZoom: false, // Désactiver le zoom double-clic
        scrollWheelZoom: false, // Désactiver le zoom molette
        boxZoom: false, // Désactiver le zoom par sélection
        keyboard: false, // Désactiver la navigation clavier
        dragging: false // Désactiver le déplacement
      })

      // Ajouter les couches de tuiles
      this.addTileLayers()
      
      // Émettre l'événement map-ready
      this.$emit('map-ready', this.map)
    },
    
    addTileLayers() {
      // Couche satellite uniquement
      this.satelliteLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
        attribution: '© Esri',
        maxZoom: 19
      })
      
      // Ajouter la couche satellite
      this.satelliteLayer.addTo(this.map)
    },
    
    updateMapData(geojsonData) {
      if (!this.map) return
      
      // Supprimer l'ancienne couche
      if (this.geojsonLayer) {
        this.map.removeLayer(this.geojsonLayer)
      }
      
      // Calculer les statistiques de température
      this.calculateTemperatureStats(geojsonData)
      
      // Créer la nouvelle couche GeoJSON
      this.geojsonLayer = L.geoJSON(geojsonData, {
        style: this.getFeatureStyle,
        onEachFeature: this.onEachFeature
      })
      
      // Ajouter la couche à la carte
      this.geojsonLayer.addTo(this.map)
      
      // Calculer les bounds exactes des données GeoJSON
      const dataBounds = this.calculateDataBounds(geojsonData)
      if (dataBounds) {
        const bounds = L.latLngBounds(
          L.latLng(dataBounds.minLat, dataBounds.minLon), // SW corner
          L.latLng(dataBounds.maxLat, dataBounds.maxLon)   // NE corner
        )
        
        // Ajuster la vue aux bounds exactes des données
        this.map.fitBounds(bounds, { 
          padding: [0, 0],
          maxZoom: 15 // Zoom maximum plus élevé
        })
        this.map.setMaxBounds(bounds)
        
        console.log('Bounds calculées:', {
          minLon: dataBounds.minLon,
          minLat: dataBounds.minLat,
          maxLon: dataBounds.maxLon,
          maxLat: dataBounds.maxLat
        })
      }
      
      // Désactiver complètement la navigation
      this.map.dragging.disable()
      this.map.touchZoom.disable()
      this.map.doubleClickZoom.disable()
      this.map.scrollWheelZoom.disable()
      this.map.boxZoom.disable()
      this.map.keyboard.disable()
    },
    
    
    calculateDataBounds(geojsonData) {
      if (!geojsonData || !geojsonData.features || geojsonData.features.length === 0) {
        return null
      }
      
      let minLon = Infinity, minLat = Infinity, maxLon = -Infinity, maxLat = -Infinity
      
      geojsonData.features.forEach(feature => {
        if (feature.geometry && feature.geometry.coordinates) {
          this.extractCoordinates(feature.geometry).forEach(([lon, lat]) => {
            minLon = Math.min(minLon, lon)
            minLat = Math.min(minLat, lat)
            maxLon = Math.max(maxLon, lon)
            maxLat = Math.max(maxLat, lat)
          })
        }
      })
      
      if (minLon === Infinity) return null
      
      // Ajouter une petite marge pour éviter que les données touchent les bords
      const margin = 0.001
      return {
        minLon: minLon - margin,
        minLat: minLat - margin,
        maxLon: maxLon + margin,
        maxLat: maxLat + margin
      }
    },
    
    extractCoordinates(geometry) {
      const coords = []
      
      if (geometry.type === 'Point') {
        coords.push([geometry.coordinates[0], geometry.coordinates[1]])
      } else if (geometry.type === 'Polygon') {
        geometry.coordinates.forEach(ring => {
          ring.forEach(coord => {
            coords.push([coord[0], coord[1]])
          })
        })
      } else if (geometry.type === 'MultiPolygon') {
        geometry.coordinates.forEach(polygon => {
          polygon.forEach(ring => {
            ring.forEach(coord => {
              coords.push([coord[0], coord[1]])
            })
          })
        })
      }
      
      return coords
    },
    
    calculateTemperatureStats(geojsonData) {
      if (!geojsonData || !geojsonData.features) return
      
      const temperatures = geojsonData.features
        .map(f => f.properties?.raster_val)
        .filter(val => val !== null && val !== undefined && !isNaN(val))
      
      if (temperatures.length > 0) {
        this.temperatureStats = {
          min: Math.min(...temperatures),
          max: Math.max(...temperatures),
          mean: temperatures.reduce((sum, temp) => sum + temp, 0) / temperatures.length
        }
      }
    },
    
    getFeatureStyle(feature) {
      const temp = feature.properties?.raster_val
      
      if (temp === null || temp === undefined || isNaN(temp)) {
        return {
          fillColor: '#808080',
          color: '#000',
          weight: 1,
          opacity: 0.7,
          fillOpacity: 0.5
        }
      }
      
      // Calculer la couleur basée sur la température
      const color = this.getTemperatureColor(temp)
      
      return {
        fillColor: color,
        color: '#000',
        weight: 1,
        opacity: 0.8,
        fillOpacity: 0.7
      }
    },
    
    getTemperatureColor(temperature) {
      if (!this.temperatureStats) return '#808080'
      
      const { min, max } = this.temperatureStats
      const normalized = (temperature - min) / (max - min)
      
      // Échelle de couleurs : bleu (froid) → vert → jaune → rouge (chaud)
      if (normalized < 0.25) {
        return this.interpolateColor('#3b82f6', '#06b6d4', normalized * 4)
      } else if (normalized < 0.5) {
        return this.interpolateColor('#06b6d4', '#10b981', (normalized - 0.25) * 4)
      } else if (normalized < 0.75) {
        return this.interpolateColor('#10b981', '#f59e0b', (normalized - 0.5) * 4)
      } else {
        return this.interpolateColor('#f59e0b', '#ef4444', (normalized - 0.75) * 4)
      }
    },
    
    interpolateColor(color1, color2, factor) {
      // Interpolation simple entre deux couleurs hexadécimales
      const hex1 = color1.replace('#', '')
      const hex2 = color2.replace('#', '')
      
      const r1 = parseInt(hex1.substr(0, 2), 16)
      const g1 = parseInt(hex1.substr(2, 2), 16)
      const b1 = parseInt(hex1.substr(4, 2), 16)
      
      const r2 = parseInt(hex2.substr(0, 2), 16)
      const g2 = parseInt(hex2.substr(2, 2), 16)
      const b2 = parseInt(hex2.substr(4, 2), 16)
      
      const r = Math.round(r1 + (r2 - r1) * factor)
      const g = Math.round(g1 + (g2 - g1) * factor)
      const b = Math.round(b1 + (b2 - b1) * factor)
      
      return `#${r.toString(16).padStart(2, '0')}${g.toString(16).padStart(2, '0')}${b.toString(16).padStart(2, '0')}`
    },
    
    onEachFeature(feature, layer) {
      // Ajouter un popup
      const props = feature.properties
      const temp = props?.raster_val
      const tempText = temp !== null && temp !== undefined ? `${temp.toFixed(2)}°C` : 'N/A'
      
      layer.bindPopup(`
        <div class="popup-content">
          <h4>Parcelle ${props?.row || ''},${props?.col || ''}</h4>
          <p><strong>Température du sol:</strong> ${tempText}</p>
        </div>
      `)
      
      // Ajouter un événement de clic
      layer.on('click', () => {
        this.selectedFeature = feature
        this.$emit('feature-click', feature)
      })
      
      // Effet de survol
      layer.on('mouseover', () => {
        layer.setStyle({
          weight: 2,
          opacity: 1
        })
      })
      
      layer.on('mouseout', () => {
        layer.setStyle(this.getFeatureStyle(feature))
      })
    },
    
    
    
    closeFeatureInfo() {
      this.selectedFeature = null
    },
    
    handleResize() {
      // Redimensionner la carte après un délai pour éviter les problèmes de performance
      if (this.map) {
        setTimeout(() => {
          this.map.invalidateSize()
        }, 100)
      }
    },
    
    // Navigation temporelle
    async loadTimeSeriesData() {
      try {
        this.timeSeriesData = await loadTimeSeriesData()
        this.availableDates = extractUniqueDates(this.timeSeriesData)
        
        if (this.availableDates.length > 0) {
          this.currentDate = this.availableDates[0]
          this.currentDateIndex = 0
          this.loadCurrentDateData()
        }
      } catch (error) {
        console.error('Erreur lors du chargement de la série temporelle:', error)
      }
    },
    
    loadCurrentDateData() {
      if (this.timeSeriesData && this.currentDate) {
        const filteredData = filterByDate(this.timeSeriesData, this.currentDate)
        this.updateMapData(filteredData)
        
        // Maintenir les bounds calculées des données
        const dataBounds = this.calculateDataBounds(filteredData)
        if (dataBounds) {
          const bounds = L.latLngBounds(
            L.latLng(dataBounds.minLat, dataBounds.minLon), // SW corner
            L.latLng(dataBounds.maxLat, dataBounds.maxLon)   // NE corner
          )
          this.map.setMaxBounds(bounds)
        }
        
        this.$emit('date-changed', {
          date: this.currentDate,
          index: this.currentDateIndex,
          total: this.totalDates
        })
      }
    },
    
    nextDate() {
      if (this.hasNextDate) {
        this.currentDateIndex++
        this.currentDate = this.availableDates[this.currentDateIndex]
        this.loadCurrentDateData()
      }
    },
    
    formatDate(dateStr) {
      if (!dateStr) return ''
      const date = new Date(dateStr)
      return date.toLocaleDateString('fr-FR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    }
  }
}
</script>

<style lang="scss" scoped>
@use '../styles/variables.scss' as *;

.interactive-map {
  position: relative;
  width: 100%;
  height: 100%;
  background: $map-bg;
  overflow: hidden; /* Empêche le débordement */
}

.map-container {
  width: 100%;
  height: 100%;
  position: relative;
  overflow: hidden; /* Contraint la carte dans son conteneur */
  
  &.map-loading {
    opacity: 0.5;
    pointer-events: none;
  }
  
  /* S'assurer que Leaflet respecte les limites */
  :deep(.leaflet-container) {
    width: 100% !important;
    height: 100% !important;
    overflow: hidden !important;
  }
}

.map-loading {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  
  .loading-content {
    text-align: center;
    
    p {
      margin-top: $spacing-md;
      color: $text-secondary;
      font-weight: 500;
    }
  }
}


.feature-info {
  position: absolute;
  bottom: $spacing-md;
  left: $spacing-md;
  background: white;
  border-radius: $border-radius-lg;
  box-shadow: $shadow-lg;
  padding: $spacing-lg;
  max-width: 300px;
  z-index: 1000;
  
  .feature-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: $spacing-md;
    
    h4 {
      font-size: $font-size-lg;
      font-weight: 600;
      color: $text-primary;
    }
    
    .close-btn {
      background: none;
      border: none;
      color: $text-secondary;
      cursor: pointer;
      padding: $spacing-xs;
      border-radius: $border-radius-sm;
      
      &:hover {
        background: $bg-hover;
      }
    }
  }
  
  .feature-details {
    .detail-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: $spacing-sm 0;
      border-bottom: 1px solid $border-light;
      
      &:last-child {
        border-bottom: none;
      }
      
      .label {
        font-weight: 500;
        color: $text-secondary;
      }
      
      .value {
        font-weight: 600;
        color: $text-primary;
        
        &.temperature {
          color: $primary-color;
          font-size: $font-size-lg;
        }
      }
    }
  }
}

// Styles pour les popups Leaflet
:deep(.leaflet-popup-content) {
  .popup-content {
    h4 {
      margin: 0 0 $spacing-sm 0;
      color: $text-primary;
      font-size: $font-size-base;
    }
    
    p {
      margin: 0;
      color: $text-secondary;
      font-size: $font-size-sm;
    }
  }
}

// Navigation temporelle
.temporal-navigation {
  position: absolute;
  bottom: $spacing-md;
  right: $spacing-md;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: $border-radius-lg;
  padding: $spacing-md;
  box-shadow: $card-shadow;
  border: 1px solid rgba(34, 197, 94, 0.2);
  z-index: 1000;
  min-width: 280px;
  
  .temporal-info {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: $spacing-sm;
    
    .current-date {
      display: flex;
      align-items: center;
      gap: $spacing-xs;
      color: $text-primary;
      font-weight: 600;
      
      i {
        color: $primary-color;
      }
    }
    
    .temporal-progress {
      color: $text-secondary;
      font-size: $font-size-sm;
      background: $bg-secondary;
      padding: $spacing-xs $spacing-sm;
      border-radius: $border-radius;
    }
  }
  
  .next-date-btn {
    width: 100%;
    background: $primary-color;
    color: white;
    border: none;
    padding: $spacing-sm $spacing-md;
    border-radius: $border-radius;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: $spacing-xs;
    
    &:hover:not(.disabled) {
      background: darken($primary-color, 10%);
      transform: translateY(-1px);
      box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
    }
    
    &.disabled {
      background: $text-muted;
      cursor: not-allowed;
      opacity: 0.6;
    }
    
    i {
      font-size: $font-size-sm;
    }
  }
}

// Responsive
@media (max-width: 768px) {
  
  .feature-info {
    bottom: $spacing-sm;
    left: $spacing-sm;
    right: $spacing-sm;
    max-width: none;
  }
  
  .temporal-navigation {
    bottom: $spacing-sm;
    right: $spacing-sm;
    left: $spacing-sm;
    min-width: auto;
    
    .temporal-info {
      flex-direction: column;
      align-items: flex-start;
      gap: $spacing-xs;
    }
  }
}
</style>
