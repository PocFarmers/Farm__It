import axios from 'axios'

// Configuration de base pour les requêtes API
const API_BASE_URL = process.env.NODE_ENV === 'production' 
  ? '/api' 
  : 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Intercepteur pour gérer les erreurs globalement
apiClient.interceptors.response.use(
  response => response,
  error => {
    console.error('Erreur API:', error)
    throw new Error(error.response?.data?.message || error.message || 'Erreur de connexion')
  }
)

/**
 * Charge les données GeoJSON depuis le serveur
 * @returns {Promise<Object>} Données GeoJSON
 */
export async function loadGeoJSONData() {
  try {
    // En mode développement, charger depuis le fichier local
    if (process.env.NODE_ENV === 'development') {
      const response = await fetch('/data/outputs/tiled_from_raster.geojson')
      if (!response.ok) {
        throw new Error(`Erreur HTTP: ${response.status}`)
      }
      return await response.json()
    }
    
    // En mode production, utiliser l'API
    const response = await apiClient.get('/geojson')
    return response.data
  } catch (error) {
    console.error('Erreur lors du chargement des données GeoJSON:', error)
    throw error
  }
}

/**
 * Charge la série temporelle complète
 * @returns {Promise<Object>} Série temporelle GeoJSON
 */
export async function loadTimeSeriesData() {
  try {
    // En mode développement, charger depuis le fichier local
    if (process.env.NODE_ENV === 'development') {
      const response = await fetch('/data/outputs/temperature_timeseries.geojson')
      if (!response.ok) {
        throw new Error(`Erreur HTTP: ${response.status}`)
      }
      return await response.json()
    }
    
    // En mode production, utiliser l'API
    const response = await apiClient.get('/timeseries')
    return response.data
  } catch (error) {
    console.error('Erreur lors du chargement de la série temporelle:', error)
    throw error
  }
}

/**
 * Extrait les dates uniques de la série temporelle
 * @param {Object} timeSeriesData - Série temporelle GeoJSON
 * @returns {Array} Dates triées
 */
export function extractUniqueDates(timeSeriesData) {
  if (!timeSeriesData || !timeSeriesData.features) {
    return []
  }

  const dates = new Set()
  timeSeriesData.features.forEach(feature => {
    if (feature.properties?.date_str) {
      dates.add(feature.properties.date_str)
    }
  })

  return Array.from(dates).sort()
}

/**
 * Filtre les données par date
 * @param {Object} timeSeriesData - Série temporelle GeoJSON
 * @param {string} date - Date au format YYYY-MM-DD
 * @returns {Object} Données GeoJSON filtrées pour cette date
 */
export function filterByDate(timeSeriesData, date) {
  if (!timeSeriesData || !timeSeriesData.features) {
    return timeSeriesData
  }

  const filteredFeatures = timeSeriesData.features.filter(feature => 
    feature.properties?.date_str === date
  )

  return {
    type: 'FeatureCollection',
    features: filteredFeatures,
    metadata: {
      ...timeSeriesData.metadata,
      currentDate: date,
      totalFeatures: filteredFeatures.length
    }
  }
}

/**
 * Charge les métadonnées des données
 * @returns {Promise<Object>} Métadonnées
 */
export async function loadMetadata() {
  try {
    const response = await apiClient.get('/metadata')
    return response.data
  } catch (error) {
    console.error('Erreur lors du chargement des métadonnées:', error)
    throw error
  }
}

/**
 * Calcule les statistiques des données GeoJSON
 * @param {Object} geojsonData - Données GeoJSON
 * @returns {Object} Statistiques calculées
 */
export function calculateStatistics(geojsonData) {
  if (!geojsonData || !geojsonData.features) {
    return {
      totalFeatures: 0,
      temperatureStats: null,
      spatialStats: null
    }
  }

  const features = geojsonData.features
  const temperatures = features
    .map(f => f.properties?.raster_val)
    .filter(val => val !== null && val !== undefined && !isNaN(val))

  if (temperatures.length === 0) {
    return {
      totalFeatures: features.length,
      temperatureStats: null,
      spatialStats: null
    }
  }

  const sortedTemps = temperatures.sort((a, b) => a - b)
  const mean = temperatures.reduce((sum, temp) => sum + temp, 0) / temperatures.length
  const variance = temperatures.reduce((sum, temp) => sum + Math.pow(temp - mean, 2), 0) / temperatures.length
  const stdDev = Math.sqrt(variance)

  return {
    totalFeatures: features.length,
    temperatureStats: {
      count: temperatures.length,
      min: Math.min(...temperatures),
      max: Math.max(...temperatures),
      mean: Math.round(mean * 100) / 100,
      median: sortedTemps[Math.floor(sortedTemps.length / 2)],
      stdDev: Math.round(stdDev * 100) / 100,
      q1: sortedTemps[Math.floor(sortedTemps.length * 0.25)],
      q3: sortedTemps[Math.floor(sortedTemps.length * 0.75)]
    },
    spatialStats: {
      bounds: calculateBounds(features),
      center: calculateCenter(features)
    }
  }
}

/**
 * Calcule les limites spatiales des features
 * @param {Array} features - Features GeoJSON
 * @returns {Object} Limites (minX, minY, maxX, maxY)
 */
function calculateBounds(features) {
  if (features.length === 0) return null

  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity

  features.forEach(feature => {
    if (feature.geometry && feature.geometry.coordinates) {
      const coords = extractCoordinates(feature.geometry)
      coords.forEach(([x, y]) => {
        minX = Math.min(minX, x)
        minY = Math.min(minY, y)
        maxX = Math.max(maxX, x)
        maxY = Math.max(maxY, y)
      })
    }
  })

  return { minX, minY, maxX, maxY }
}

/**
 * Calcule le centre des features
 * @param {Array} features - Features GeoJSON
 * @returns {Object} Centre (lat, lng)
 */
function calculateCenter(features) {
  const bounds = calculateBounds(features)
  if (!bounds) return null

  return {
    lat: (bounds.minY + bounds.maxY) / 2,
    lng: (bounds.minX + bounds.maxX) / 2
  }
}

/**
 * Extrait toutes les coordonnées d'une géométrie
 * @param {Object} geometry - Géométrie GeoJSON
 * @returns {Array} Coordonnées [x, y]
 */
function extractCoordinates(geometry) {
  const coords = []
  
  function processCoordinates(coordArray) {
    if (Array.isArray(coordArray[0])) {
      coordArray.forEach(processCoordinates)
    } else {
      coords.push([coordArray[0], coordArray[1]])
    }
  }
  
  if (geometry.coordinates) {
    processCoordinates(geometry.coordinates)
  }
  
  return coords
}

/**
 * Filtre les features par plage de température
 * @param {Object} geojsonData - Données GeoJSON
 * @param {number} minTemp - Température minimale
 * @param {number} maxTemp - Température maximale
 * @returns {Object} Données GeoJSON filtrées
 */
export function filterByTemperature(geojsonData, minTemp, maxTemp) {
  if (!geojsonData || !geojsonData.features) {
    return geojsonData
  }

  const filteredFeatures = geojsonData.features.filter(feature => {
    const temp = feature.properties?.raster_val
    return temp !== null && temp !== undefined && temp >= minTemp && temp <= maxTemp
  })

  return {
    ...geojsonData,
    features: filteredFeatures
  }
}

/**
 * Groupe les features par plages de température
 * @param {Object} geojsonData - Données GeoJSON
 * @param {number} numRanges - Nombre de plages
 * @returns {Array} Groupes de features
 */
export function groupByTemperatureRanges(geojsonData, numRanges = 5) {
  if (!geojsonData || !geojsonData.features) {
    return []
  }

  const temperatures = geojsonData.features
    .map(f => f.properties?.raster_val)
    .filter(val => val !== null && val !== undefined && !isNaN(val))

  if (temperatures.length === 0) return []

  const min = Math.min(...temperatures)
  const max = Math.max(...temperatures)
  const rangeSize = (max - min) / numRanges

  const groups = Array.from({ length: numRanges }, (_, i) => ({
    min: min + i * rangeSize,
    max: min + (i + 1) * rangeSize,
    features: [],
    count: 0
  }))

  geojsonData.features.forEach(feature => {
    const temp = feature.properties?.raster_val
    if (temp !== null && temp !== undefined && !isNaN(temp)) {
      const groupIndex = Math.min(
        Math.floor((temp - min) / rangeSize),
        numRanges - 1
      )
      groups[groupIndex].features.push(feature)
      groups[groupIndex].count++
    }
  })

  return groups
}

export default {
  loadGeoJSONData,
  loadTimeSeriesData,
  loadMetadata,
  calculateStatistics,
  filterByTemperature,
  groupByTemperatureRanges,
  extractUniqueDates,
  filterByDate
}
