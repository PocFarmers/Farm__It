<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <h2><i class="fas fa-tractor"></i> Tableau de Bord Agricole</h2>
      <div class="header-actions">
        <button @click="refreshStats" class="btn btn-sm" :disabled="loading">
          <i class="fas fa-sync-alt" :class="{ 'fa-spin': loading }"></i>
        </button>
      </div>
    </div>

    <div class="dashboard-content">
      <!-- Statistiques générales -->
      <div class="stats-overview">
        <div class="stat-card">
          <div class="stat-icon">
            <i class="fas fa-seedling"></i>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ statistics.totalFeatures }}</div>
            <div class="stat-label">Parcelles</div>
          </div>
        </div>
        
        <div class="stat-card">
          <div class="stat-icon temperature">
            <i class="fas fa-thermometer-half"></i>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ temperatureStats?.mean?.toFixed(1) || 'N/A' }}°C</div>
            <div class="stat-label">Température du sol</div>
          </div>
        </div>
      </div>

      <!-- Graphique de distribution des températures -->
      <div class="chart-section">
        <h3><i class="fas fa-chart-bar"></i> Distribution des températures du sol</h3>
        <div class="chart-container">
          <canvas ref="temperatureChart" width="300" height="200"></canvas>
        </div>
      </div>

      <!-- Statistiques détaillées -->
      <div class="detailed-stats">
        <h3><i class="fas fa-info-circle"></i> Analyse du sol</h3>
        <div class="stats-grid">
          <div class="stat-item">
            <span class="stat-label">Min:</span>
            <span class="stat-value">{{ temperatureStats?.min?.toFixed(2) || 'N/A' }}°C</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">Max:</span>
            <span class="stat-value">{{ temperatureStats?.max?.toFixed(2) || 'N/A' }}°C</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">Médiane:</span>
            <span class="stat-value">{{ temperatureStats?.median?.toFixed(2) || 'N/A' }}°C</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">Écart-type:</span>
            <span class="stat-value">{{ temperatureStats?.stdDev?.toFixed(2) || 'N/A' }}°C</span>
          </div>
        </div>
      </div>

      <!-- Plages de température -->
      <div class="temperature-ranges">
        <h3><i class="fas fa-layer-group"></i> Zones de température</h3>
        <div class="ranges-list">
          <div 
            v-for="(range, index) in temperatureRanges" 
            :key="index"
            class="range-item"
            @click="selectRange(range)"
            :class="{ active: selectedRange === range }"
          >
            <div class="range-bar">
              <div 
                class="range-fill" 
                :style="{ width: `${(range.count / maxRangeCount) * 100}%` }"
              ></div>
            </div>
            <div class="range-info">
              <div class="range-temp">
                {{ range.min.toFixed(1) }}°C - {{ range.max.toFixed(1) }}°C
              </div>
              <div class="range-count">{{ range.count }} parcelles</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Feature sélectionnée -->
      <div v-if="selectedFeature" class="selected-feature">
        <h3><i class="fas fa-map-marker-alt"></i> Parcelle sélectionnée</h3>
        <div class="feature-details">
          <div class="feature-item">
            <span class="label">Position:</span>
            <span class="value">Ligne {{ selectedFeature.properties.row }}, Colonne {{ selectedFeature.properties.col }}</span>
          </div>
          <div class="feature-item">
            <span class="label">Température du sol:</span>
            <span class="value temperature">
              {{ selectedFeature.properties.raster_val?.toFixed(2) }}°C
            </span>
          </div>
          <div class="feature-item">
            <span class="label">Type:</span>
            <span class="value">{{ selectedFeature.geometry?.type }}</span>
          </div>
        </div>
      </div>

      <!-- Contrôles de filtrage -->
      <div class="filter-controls">
        <h3><i class="fas fa-filter"></i> Filtres de température</h3>
        <div class="filter-group">
          <label for="minTemp">Température min (°C):</label>
          <input 
            id="minTemp"
            v-model.number="filterMinTemp" 
            type="number" 
            step="0.1"
            class="filter-input"
            @input="applyFilters"
          />
        </div>
        <div class="filter-group">
          <label for="maxTemp">Température max (°C):</label>
          <input 
            id="maxTemp"
            v-model.number="filterMaxTemp" 
            type="number" 
            step="0.1"
            class="filter-input"
            @input="applyFilters"
          />
        </div>
        <button @click="resetFilters" class="btn btn-sm btn-secondary">
          <i class="fas fa-undo"></i>
          Réinitialiser
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { Chart, registerables } from 'chart.js'
import { calculateStatistics, groupByTemperatureRanges } from '../services/apiService'

Chart.register(...registerables)

export default {
  name: 'Dashboard',
  props: {
    geojsonData: {
      type: Object,
      default: null
    },
    selectedFeature: {
      type: Object,
      default: null
    },
    loading: {
      type: Boolean,
      default: false
    }
  },
  emits: ['feature-select'],
  data() {
    return {
      statistics: {
        totalFeatures: 0,
        temperatureStats: null,
        spatialStats: null
      },
      temperatureChart: null,
      temperatureRanges: [],
      selectedRange: null,
      filterMinTemp: null,
      filterMaxTemp: null,
      maxRangeCount: 0
    }
  },
  computed: {
    temperatureStats() {
      return this.statistics.temperatureStats
    }
  },
  watch: {
    geojsonData: {
      handler(newData) {
        if (newData) {
          this.updateStatistics(newData)
        }
      },
      immediate: true
    }
  },
  mounted() {
    this.initChart()
  },
  beforeUnmount() {
    if (this.temperatureChart) {
      this.temperatureChart.destroy()
    }
  },
  methods: {
    updateStatistics(geojsonData) {
      this.statistics = calculateStatistics(geojsonData)
      this.temperatureRanges = groupByTemperatureRanges(geojsonData, 5)
      this.maxRangeCount = Math.max(...this.temperatureRanges.map(r => r.count))
      this.updateChart()
    },
    
    initChart() {
      if (!this.$refs.temperatureChart) return
      
      const ctx = this.$refs.temperatureChart.getContext('2d')
      this.temperatureChart = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: [],
          datasets: [{
            label: 'Nombre de tuiles',
            data: [],
            backgroundColor: 'rgba(37, 99, 235, 0.6)',
            borderColor: 'rgba(37, 99, 235, 1)',
            borderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              display: false
            }
          },
          scales: {
            y: {
              beginAtZero: true,
              ticks: {
                stepSize: 1
              }
            },
            x: {
              ticks: {
                maxRotation: 45
              }
            }
          }
        }
      })
    },
    
    updateChart() {
      if (!this.temperatureChart || !this.temperatureRanges.length) return
      
      const labels = this.temperatureRanges.map((range, index) => 
        `${range.min.toFixed(1)}°C - ${range.max.toFixed(1)}°C`
      )
      const data = this.temperatureRanges.map(range => range.count)
      
      this.temperatureChart.data.labels = labels
      this.temperatureChart.data.datasets[0].data = data
      this.temperatureChart.update()
    },
    
    selectRange(range) {
      this.selectedRange = range
      // Émettre un événement pour filtrer la carte
      this.$emit('feature-select', range)
    },
    
    applyFilters() {
      // Logique de filtrage à implémenter
      console.log('Filtres appliqués:', {
        min: this.filterMinTemp,
        max: this.filterMaxTemp
      })
    },
    
    resetFilters() {
      this.filterMinTemp = null
      this.filterMaxTemp = null
      this.selectedRange = null
      this.applyFilters()
    },
    
    refreshStats() {
      if (this.geojsonData) {
        this.updateStatistics(this.geojsonData)
      }
    }
  }
}
</script>

<style lang="scss" scoped>
@use '../styles/variables.scss' as *;

.dashboard {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: $dashboard-bg;
}

.dashboard-header {
  padding: $spacing-lg;
  border-bottom: 1px solid $border-color;
  background: $card-bg;
  display: flex;
  justify-content: space-between;
  align-items: center;
  
  h2 {
    font-size: $font-size-xl;
    font-weight: 600;
    color: $text-primary;
    display: flex;
    align-items: center;
    gap: $spacing-sm;
    
    i {
      color: $primary-color;
    }
  }
  
  .header-actions {
    display: flex;
    gap: $spacing-sm;
  }
}

.dashboard-content {
  flex: 1;
  overflow-y: auto;
  padding: $spacing-md; /* Réduire le padding */
  display: flex;
  flex-direction: column;
  gap: $spacing-md; /* Réduire l'espacement */
  max-height: 100%; /* Limiter la hauteur */
}

.stats-overview {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: $spacing-md;
  
  .stat-card {
    background: $card-bg;
    border-radius: $border-radius-lg;
    padding: $spacing-lg;
    box-shadow: $card-shadow;
    display: flex;
    align-items: center;
    gap: $spacing-md;
    
    .stat-icon {
      width: 48px;
      height: 48px;
      border-radius: $border-radius-md;
      display: flex;
      align-items: center;
      justify-content: center;
      background: rgba($primary-color, 0.1);
      color: $primary-color;
      font-size: $font-size-xl;
      
      &.temperature {
        background: rgba($warning-color, 0.1);
        color: $warning-color;
      }
    }
    
    .stat-content {
      .stat-value {
        font-size: $font-size-2xl;
        font-weight: 700;
        color: $text-primary;
        line-height: 1;
      }
      
      .stat-label {
        font-size: $font-size-sm;
        color: $text-secondary;
        margin-top: $spacing-xs;
      }
    }
  }
}

.chart-section, .detailed-stats, .temperature-ranges, .selected-feature, .filter-controls {
  background: $card-bg;
  border-radius: $border-radius-lg;
  padding: $spacing-md; /* Réduire le padding */
  box-shadow: $card-shadow;
  
  h3 {
    font-size: $font-size-lg;
    font-weight: 600;
    color: $text-primary;
    margin-bottom: $spacing-md;
    display: flex;
    align-items: center;
    gap: $spacing-sm;
    
    i {
      color: $primary-color;
    }
  }
}

.chart-container {
  height: 150px; /* Réduire la hauteur */
  position: relative;
}

.stats-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: $spacing-md;
  
  .stat-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: $spacing-sm;
    background: $bg-secondary;
    border-radius: $border-radius-md;
    
    .stat-label {
      font-weight: 500;
      color: $text-secondary;
    }
    
    .stat-value {
      font-weight: 600;
      color: $text-primary;
      
      &.temperature {
        color: $primary-color;
      }
    }
  }
}

.ranges-list {
  display: flex;
  flex-direction: column;
  gap: $spacing-sm;
  
  .range-item {
    display: flex;
    align-items: center;
    gap: $spacing-md;
    padding: $spacing-sm;
    border-radius: $border-radius-md;
    cursor: pointer;
    transition: all $transition-normal;
    background: $bg-secondary;
    
    &:hover {
      background: $bg-hover;
    }
    
    &.active {
      background: rgba($primary-color, 0.1);
      border: 1px solid $primary-color;
    }
    
    .range-bar {
      flex: 1;
      height: 8px;
      background: $border-color;
      border-radius: 4px;
      overflow: hidden;
      
      .range-fill {
        height: 100%;
        background: linear-gradient(90deg, $temp-cold, $temp-hot);
        transition: width $transition-normal;
      }
    }
    
    .range-info {
      min-width: 120px;
      text-align: right;
      
      .range-temp {
        font-size: $font-size-sm;
        font-weight: 500;
        color: $text-primary;
      }
      
      .range-count {
        font-size: $font-size-xs;
        color: $text-secondary;
      }
    }
  }
}

.selected-feature {
  .feature-details {
    display: flex;
    flex-direction: column;
    gap: $spacing-sm;
    
    .feature-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: $spacing-sm;
      background: $bg-secondary;
      border-radius: $border-radius-md;
      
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

.filter-controls {
  .filter-group {
    margin-bottom: $spacing-md;
    
    label {
      display: block;
      font-weight: 500;
      color: $text-secondary;
      margin-bottom: $spacing-xs;
      font-size: $font-size-sm;
    }
    
    .filter-input {
      width: 100%;
      padding: $spacing-sm;
      border: 1px solid $border-color;
      border-radius: $border-radius-md;
      font-size: $font-size-sm;
      
      &:focus {
        outline: none;
        border-color: $primary-color;
        box-shadow: 0 0 0 2px rgba($primary-color, 0.2);
      }
    }
  }
}

// Responsive
@media (max-width: 768px) {
  .stats-overview {
    grid-template-columns: 1fr;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .dashboard-content {
    padding: $spacing-md;
    gap: $spacing-md;
  }
}
</style>
