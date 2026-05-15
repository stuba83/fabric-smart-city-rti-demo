# Smart City Ontology Design

## Overview

The ontology layer is the semantic backbone of the Fabric Smart City platform. It defines how entities from five urban domains relate to each other, and how real-time streams connect to analytical dimensions and external municipal data.

The ontology is implemented using:
- **KQL Materialized Views** in Eventhouse for live cross-domain joins
- **Delta Lake tables** in the Lakehouse for static entity storage
- **JSON-LD definitions** (`smart_city_ontology.json`) for semantic interoperability

---

## Core Entities

### 📍 Location & Geography
| Entity | Type | Source |
|---|---|---|
| `District` | Dimension | Static / Municipal GIS |
| `Zone` | Dimension | Static (residential, commercial, industrial) |
| `GeoPoint` | Attribute | Lat/Lon on all device and event records |
| `InfrastructureAsset` | Dimension | Municipal asset registry |

### 👥 Demographics
| Entity | Type | Source |
|---|---|---|
| `DistrictDemographics` | Dimension | Census / Municipal data |
| `PopulationDensity` | Metric | Updated quarterly |
| `AgeDistribution` | Metric | Aggregated bands (0-14, 15-64, 65+) |
| `SocioeconomicIndex` | Metric | Composite municipal index |

### 🔌 Device Registry
| Entity | Type | Source |
|---|---|---|
| `Device` | Dimension | IoT device registry |
| `DeviceType` | Attribute | signal, camera, meter, sensor |
| `DeviceStatus` | RT Attribute | Enriched from RTI stream |
| `MaintenanceSchedule` | Attribute | Municipal maintenance system |

---

## Domain Entity Map

```
SmartCity
├── District (DimDistrict)
│   ├── id, name, zone_type, area_km2
│   ├── Demographics → DistrictDemographics
│   │   ├── population, density_per_km2
│   │   ├── age_0_14_pct, age_15_64_pct, age_65plus_pct
│   │   └── socioeconomic_index (1-10)
│   │
│   ├── Infrastructure → InfrastructureAsset
│   │   ├── TrafficSignal → TrafficSignals_RT (Eventhouse)
│   │   ├── UtilityMeter → UtilityMeters_RT (Eventhouse)
│   │   ├── SecurityCamera → CameraAlerts_RT (Eventhouse)
│   │   └── EnvSensor → EnvSensors_RT (Eventhouse)
│   │
│   └── Analytics → Lakehouse Fact Tables
│       ├── FactTraffic (daily aggregates)
│       ├── FactUtility (daily consumption)
│       ├── FactIncident (incident log)
│       ├── FactServiceRequest (citizen requests)
│       └── FactEnvironment (daily AQI / readings)
│
└── MunicipalSystems (External)
    ├── PermitSystem → DimPermit
    ├── BudgetSystem → DimBudgetAllocation
    └── MaintenanceSystem → DimMaintenanceSchedule
```

---

## Relationship Rules

| From | To | Relationship | Cardinality |
|---|---|---|---|
| Device | District | `located_in` | Many-to-one |
| Device | InfrastructureAsset | `is_instance_of` | Many-to-one |
| RTI Event | Device | `emitted_by` | Many-to-one |
| RTI Event | District | `occurred_in` (via Device) | Many-to-one |
| FactTable | District | `aggregated_for` | Many-to-one |
| FactTable | DimTime | `measured_at` | Many-to-one |
| District | Demographics | `described_by` | One-to-one |

---

## KQL Ontology Join Pattern

The canonical ontology query pattern in KQL joins RTI streams with static dimensions:

```kql
// Ontology join: RTI event + Device registry + District + Demographics
TrafficSignals_RT
| where ingestion_time() > ago(5m)
| join kind=leftouter (
    DimDevice
    | project device_id, district_id, location_lat, location_lon, asset_type
) on device_id
| join kind=leftouter (
    DimDistrict
    | project district_id, district_name, zone_type
) on district_id
| join kind=leftouter (
    DimDemographics
    | project district_id, population, density_per_km2, socioeconomic_index
) on district_id
| project 
    timestamp, device_id, district_name, zone_type,
    signal_phase, vehicle_count, avg_speed_kmh,
    population, density_per_km2, socioeconomic_index,
    location_lat, location_lon
```

---

## Ontology Use Cases

### 1. Congestion vs. Demographics Correlation
*"Are high-density, low-income districts experiencing longer red light cycles?"*
→ Join `TrafficSignals_RT` + `DimDemographics` + `FactTraffic`

### 2. Utility Consumption Pattern by Zone Type
*"Do commercial zones show higher water waste during off-hours?"*
→ Join `UtilityMeters_RT` + `DimDistrict.zone_type` + `DimTime.hour`

### 3. Incident Heatmap with Population Context
*"Camera alert density normalized by district population"*
→ Join `CameraAlerts_RT` + `DimDemographics.population` + `DimDistrict`

### 4. Air Quality vs. Traffic Density
*"Real-time AQI correlated with current vehicle count per zone"*
→ Join `EnvSensors_RT` + `TrafficSignals_RT` on `district_id`

### 5. Service Request SLA by Socioeconomic Index
*"Are lower-income districts experiencing slower government response times?"*
→ Join `FactServiceRequest` + `DimDemographics.socioeconomic_index`
