# Smart City Domains — Technical Reference

## Overview

Each domain in the Smart City platform follows a consistent pattern:
1. **Real-time stream** → Eventhouse KQL table (live telemetry)
2. **Materialized views** → Aggregated KQL views (5-min, 15-min, 1-hour windows)
3. **Analytical facts** → Lakehouse Delta table (daily aggregates, 2-year history)
4. **Ontology join** → Cross-domain KQL function enriching RTI with dimensions

---

## 🚦 Domain 1: Traffic & Mobility

### Objective
Monitor real-time congestion, optimize signal timing, track fleet performance.

### Real-Time Tables
| Table | Events/min (demo) | Key Fields |
|---|---|---|
| `TrafficSignals_RT` | ~40-60 | signal_phase, vehicle_count, avg_speed_kmh, congestion_level |
| `FleetGPS_RT` | ~15-20 | vehicle_id, fleet_type, speed_kmh, schedule_deviation_min |

### Analytical Tables
| Table | Granularity | Key Measures |
|---|---|---|
| `FactTraffic` | Hourly per district | avg_vehicle_count, avg_speed_kmh, congestion_hours_* |
| `FactFleet` | Daily per route | on_time_trips, avg_deviation_min, avg_passengers |

### Key KPIs
- **Congestion Index** = % signals in HIGH or CRITICAL state
- **Signal Cycle Efficiency** = avg % of green time with vehicle throughput
- **Fleet On-Time Rate** = % trips within ±3 min of schedule
- **Average Network Speed** = city-wide avg speed by hour

### Simulation Behavior
- Vehicle counts follow rush-hour pattern (7-9AM, 5-7PM peaks)
- Industrial zones have 20% higher baseline traffic
- 5% probability of CRITICAL congestion events
- Fleet schedule deviation follows normal distribution (μ=0, σ=5 min)

---

## 💧 Domain 2: Utilities (Water, Energy, Waste)

### Objective
Detect leaks and outages in real-time, optimize waste collection routes, track consumption vs. baseline.

### Real-Time Tables
| Table | Events/min (demo) | Key Fields |
|---|---|---|
| `UtilityMeters_RT` | ~25-35 | utility_type, anomaly_detected, anomaly_type, flow_rate, consumption_15min |
| `WasteBins_RT` | ~12-18 | fill_level_pct, bin_type, collection_due, contamination_detected |

### Analytical Tables
| Table | Granularity | Key Measures |
|---|---|---|
| `FactUtility` | Daily per district per type | total_consumption, anomaly_count, consumption_variance_pct |
| `FactWaste` | Daily per district per bin type | total_collections, missed_collections, avg_fill_at_collection_pct |

### Key KPIs
- **Anomaly Rate** = anomalies / total meter readings (target < 2%)
- **Consumption Variance** = % deviation from seasonal baseline
- **Collection Efficiency** = % bins collected before >85% fill
- **Contamination Rate** = % contaminated pickups (recycling quality metric)

### Simulation Behavior
- 5% anomaly rate (LEAK, SURGE, OUTAGE)
- Water consumption follows seasonal sinusoidal pattern (±15%)
- Bin fill rates grow until collection event; commercial zones fill faster
- Voltage readings follow normal distribution around 220V (energy meters)

---

## 📷 Domain 3: Public Safety

### Objective
Real-time detection of security incidents from camera AI, fast emergency dispatch, false positive monitoring.

### Real-Time Tables
| Table | Events/min (demo) | Key Fields |
|---|---|---|
| `CameraAlerts_RT` | ~8-15 | alert_type, severity, confidence_score, false_positive |
| `EmergencyDispatch_RT` | ~0-2 | incident_type, dispatch_time_sec, status |
| `SecurityAlerts_RT` | ~1-3 | alert_source, alert_type, response_time_sec |

### Analytical Tables
| Table | Granularity | Key Measures |
|---|---|---|
| `FactIncident` | Per incident | dispatch_time_sec, resolution_time_min, sla_met |
| `FactCameraAlert` | Daily per district per type | false_positive_rate_pct, avg_confidence_score |

### Alert Types Simulated
| Type | Description | Typical Severity |
|---|---|---|
| `CROWD_DENSITY` | Overcrowding in public spaces | MEDIUM-HIGH |
| `ABANDONED_OBJECT` | Unattended bag/package | HIGH |
| `INTRUSION` | Unauthorized entry | HIGH-CRITICAL |
| `TRAFFIC_VIOLATION` | Red light, wrong way | LOW-MEDIUM |
| `FIRE_SMOKE` | Fire or smoke detection | CRITICAL |
| `FIGHT` | Physical altercation | HIGH-CRITICAL |

### Key KPIs
- **Average Dispatch Time** = seconds from incident to unit dispatch (target < 5 min)
- **False Positive Rate** = % alerts confirmed as false (target < 15%)
- **SLA Compliance** = % incidents dispatched within target response time
- **Unacknowledged Alert Rate** = % HIGH/CRITICAL alerts with no response

### Simulation Behavior
- Alert severity weighted: 40% LOW, 35% MEDIUM, 18% HIGH, 7% CRITICAL
- False positives more likely when confidence_score < 0.65
- Emergency dispatch has 30% probability per interval (low frequency = realistic)
- Dispatch times follow normal distribution (μ=180s, σ=60s)

---

## 👤 Domain 4: Citizen Services

### Objective
Track digital service request volume, SLA compliance, channel adoption, and citizen satisfaction.

### Real-Time Tables
| Table | Events/min (demo) | Key Fields |
|---|---|---|
| `ServiceRequests_RT` | ~2-4 | service_type, channel, priority, status, sla_hours |

### Analytical Tables
| Table | Granularity | Key Measures |
|---|---|---|
| `FactServiceRequest` | Daily per district per type | resolution_rate_pct, avg_resolution_hours, sla_breached_count |

### Service Types Simulated
`POTHOLE`, `STREETLIGHT`, `NOISE`, `GARBAGE`, `PERMIT`, `WATER_ISSUE`, `OTHER`

### Channel Distribution
- `MOBILE_APP`: 45% (digital)
- `WEB_PORTAL`: 35% (digital)
- `KIOSK`: 10% (traditional)
- `CALL_CENTER`: 10% (traditional)

### Key KPIs
- **Digital Adoption Rate** = % requests via MOBILE_APP + WEB_PORTAL (target > 70%)
- **SLA Compliance Rate** = % resolved within SLA hours (target > 90%)
- **Avg Resolution Hours** = time from submission to closed
- **Citizen Satisfaction Score** = avg 1-5 rating (target > 4.0)

---

## 🌿 Domain 5: Environment

### Objective
Real-time air quality monitoring, noise pollution tracking, heat island detection, and population risk assessment.

### Real-Time Tables
| Table | Events/min (demo) | Key Fields |
|---|---|---|
| `EnvSensors_RT` | ~15-25 | aqi, aqi_category, pm25, pm10, co2_ppm, no2_ppb, temperature_c, noise_db |

### AQI Categories
| Category | AQI Range | Action |
|---|---|---|
| GOOD | 0-49 | None |
| MODERATE | 50-99 | Sensitive groups watch |
| UNHEALTHY_SENSITIVE | 100-149 | At-risk groups limit outdoor |
| UNHEALTHY | 150-199 | All groups limit outdoor |
| VERY_UNHEALTHY | 200-299 | Health alert |
| HAZARDOUS | 300+ | Emergency conditions |

### Analytical Tables
| Table | Granularity | Key Measures |
|---|---|---|
| `FactEnvironment` | Daily per district | avg_aqi, hours_*_aqi, avg_pm25, night_noise_violations |

### Key KPIs
- **City Average AQI** = population-weighted average AQI across all districts
- **Population in Unhealthy AQI Zones** = residents in districts with AQI ≥ 100
- **Night Noise Violations** = hours where noise_db > 70dB between 10PM-6AM
- **Environmental Vulnerability Index** = composite (AQI × demographics)

### Simulation Behavior
- Industrial zones have 1.8× baseline AQI; commercial 1.3×; residential 1.0×
- AQI follows seasonal sinusoidal pattern (higher in dry season)
- PM2.5 correlates with AQI (AQI × 0.18 + noise)
- Temperature follows Gaussian distribution (μ=26°C, σ=3°C)
