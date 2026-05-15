# Real-Time Dashboard — Tile Definitions
**Fabric Real-Time Dashboard: `SmartCity-RTI-Dashboard`**  
Data source: `SmartCityDB` (Eventhouse)

---

## Setup Instructions

1. Go to your Fabric Workspace → **+ New** → **Real-Time Dashboard**
2. Name it: `SmartCity-RTI-Dashboard`
3. Click **+ Add data source** → select `SmartCityEventhouse` → `SmartCityDB`
4. Set **Auto-refresh** to: `30 seconds`
5. Add tiles below using **+ Add tile** → **Query**

---

## Page 1 — City Overview (Executive)

### Tile 1.1 — City Health Scorecard (Table)
**Title:** `City Health by District`  
**Visual:** Table  
**Query:**
```kql
let traffic_health =
    TrafficSignals_RT | where ingestion_time() > ago(5m)
    | summarize score = round(100 - (100.0 * countif(congestion_level in ("HIGH","CRITICAL")) / count()), 1) by district_id
    | extend domain = "Traffic";
let utility_health =
    UtilityMeters_RT | where ingestion_time() > ago(5m)
    | summarize score = round(100 - (100.0 * countif(anomaly_detected == true) / count()), 1) by district_id
    | extend domain = "Utilities";
let safety_health =
    CameraAlerts_RT | where ingestion_time() > ago(5m)
    | summarize score = round(100 - (100.0 * countif(severity in ("HIGH","CRITICAL")) / count()), 1) by district_id
    | extend domain = "Safety";
let env_health =
    EnvSensors_RT | where ingestion_time() > ago(5m)
    | summarize score = round(100 - (avg(aqi) / 5), 1) by district_id
    | extend domain = "Environment";
traffic_health | union utility_health | union safety_health | union env_health
| join kind=leftouter (DimDistrict | project district_id, district_name) on district_id
| summarize composite_score = round(avg(score), 1) by district_name
| extend status = case(composite_score >= 80, "🟢 HEALTHY", composite_score >= 60, "🟡 MODERATE", composite_score >= 40, "🟠 AT RISK", "🔴 CRITICAL")
| order by composite_score asc
```

### Tile 1.2 — Active Alerts Count (Stat)
**Title:** `Active High/Critical Alerts`  
**Visual:** Stat card  
```kql
CameraAlerts_RT
| where ingestion_time() > ago(5m) and severity in ("HIGH","CRITICAL") and alert_acknowledged == false
| count
```

### Tile 1.3 — Active Utility Anomalies (Stat)
**Title:** `Utility Anomalies (Live)`  
**Visual:** Stat card  
```kql
UtilityMeters_RT | where ingestion_time() > ago(5m) and anomaly_detected == true | count
```

### Tile 1.4 — Active Incidents (Stat)
**Title:** `Open Emergency Incidents`  
**Visual:** Stat card  
```kql
MV_ActiveIncidents | count
```

### Tile 1.5 — Average City AQI (Stat)
**Title:** `Current City AQI`  
**Visual:** Stat card  
```kql
EnvSensors_RT | where ingestion_time() > ago(5m) | summarize round(avg(aqi),1)
```

### Tile 1.6 — Event Rate Time Series (Line chart)
**Title:** `Real-Time Event Ingestion Rate`  
**Visual:** Line chart  
```kql
union 
    (TrafficSignals_RT | where ingestion_time() > ago(1h) | summarize count() by bin(ingestion_time(), 1m) | extend source = "Traffic"),
    (UtilityMeters_RT  | where ingestion_time() > ago(1h) | summarize count() by bin(ingestion_time(), 1m) | extend source = "Utilities"),
    (CameraAlerts_RT   | where ingestion_time() > ago(1h) | summarize count() by bin(ingestion_time(), 1m) | extend source = "Safety"),
    (EnvSensors_RT     | where ingestion_time() > ago(1h) | summarize count() by bin(ingestion_time(), 1m) | extend source = "Environment")
| project ingestion_time_1m, count_, source
| order by ingestion_time_1m asc
```
X-axis: `ingestion_time_1m`, Y-axis: `count_`, Series: `source`

---

## Page 2 — Traffic & Mobility

### Tile 2.1 — Congestion by District (Bar chart)
**Title:** `Current Congestion Level`  
```kql
TrafficSignals_RT
| where ingestion_time() > ago(2m)
| summarize critical = countif(congestion_level=="CRITICAL"), high = countif(congestion_level=="HIGH"), total = count() by district_id
| join kind=leftouter (DimDistrict | project district_id, district_name) on district_id
| extend congestion_pct = round(100.0*(critical+high)/total, 1)
| project district_name, congestion_pct
| order by congestion_pct desc
```

### Tile 2.2 — Average Speed Time Series (Line chart)
**Title:** `Avg Speed km/h — Last 2 Hours`  
```kql
MV_TrafficSpeed_1h
| where timestamp > ago(2h)
| join kind=leftouter (DimDistrict | project district_id, district_name) on district_id
| project timestamp, district_name, avg_speed_kmh
| order by timestamp asc
```

### Tile 2.3 — Fleet Status (Table)
**Title:** `Fleet — Live Status`  
```kql
MV_FleetLastKnown
| project vehicle_id, fleet_type, district_id, speed_kmh, schedule_deviation_min, passenger_count, engine_status
| extend on_time = iff(abs(schedule_deviation_min) <= 3, "✅ On Time", "⚠️ Delayed")
| order by abs(schedule_deviation_min) desc
```

---

## Page 3 — Utilities

### Tile 3.1 — Water Consumption by District (Bar chart)
**Title:** `Water Consumption — Last Hour (m³)`  
```kql
MV_UtilityConsumption_15min
| where timestamp > ago(1h) and utility_type == "WATER"
| summarize total_m3 = round(sum(total_consumption), 1) by district_id
| join kind=leftouter (DimDistrict | project district_id, district_name) on district_id
| project district_name, total_m3
| order by total_m3 desc
```

### Tile 3.2 — Active Anomalies Map (Table with coordinates)
**Title:** `Active Utility Anomalies`  
```kql
UtilityMeters_RT
| where ingestion_time() > ago(5m) and anomaly_detected == true
| join kind=leftouter (DimDevice | project device_id, location_lat, location_lon, district_id) on device_id
| join kind=leftouter (DimDistrict | project district_id, district_name) on district_id
| project timestamp, district_name, utility_type, anomaly_type, flow_rate=round(flow_rate,2), location_lat, location_lon
| order by timestamp desc
```

### Tile 3.3 — Bins Needing Collection (Stat + Table)
**Title:** `Waste Bins >85% Full`  
```kql
WasteBins_RT
| summarize arg_max(timestamp, fill_level_pct, bin_type) by device_id, district_id
| where fill_level_pct > 85
| join kind=leftouter (DimDistrict | project district_id, district_name) on district_id
| summarize urgent_bins = count() by district_name
| order by urgent_bins desc
```

---

## Page 4 — Public Safety

### Tile 4.1 — Camera Alert Heatmap by Type (Bar chart)
**Title:** `Alert Types — Last 30 Minutes`  
```kql
CameraAlerts_RT
| where ingestion_time() > ago(30m)
| summarize count() by alert_type, severity
| order by count_ desc
```

### Tile 4.2 — High/Critical Alerts Feed (Table)
**Title:** `🚨 Active High/Critical Alerts`  
```kql
CameraAlerts_RT
| where ingestion_time() > ago(10m) and severity in ("HIGH","CRITICAL")
| join kind=leftouter (DimDistrict | project district_id, district_name) on district_id
| project timestamp, district_name, alert_type, severity, confidence_score=round(confidence_score,2), response_dispatched
| order by timestamp desc
| take 20
```

### Tile 4.3 — Response Time by Incident Type (Bar chart)
**Title:** `Avg Emergency Response Time (min) — Today`  
```kql
EmergencyDispatch_RT
| where ingestion_time() > ago(24h)
| summarize avg_response_min = round(avg(dispatch_time_sec)/60, 1) by incident_type
| order by avg_response_min desc
```

---

## Page 5 — Environment

### Tile 5.1 — AQI by District (Bar chart with color)
**Title:** `Current AQI by District`  
```kql
MV_AQI_Current
| summarize avg_aqi = round(avg(aqi),1) by district_id
| join kind=leftouter (DimDistrict | project district_id, district_name) on district_id
| project district_name, avg_aqi
| order by avg_aqi desc
```

### Tile 5.2 — AQI Time Series (Line chart)
**Title:** `AQI Trend — Last 6 Hours`  
```kql
MV_AirQuality_10min
| where timestamp > ago(6h)
| join kind=leftouter (DimDistrict | project district_id, district_name) on district_id
| summarize avg_aqi = round(avg(avg_aqi),1) by district_name, bin(timestamp, 10m)
| order by timestamp asc
```

### Tile 5.3 — Population at Risk (Stat)
**Title:** `Population in Unhealthy AQI Zones`  
```kql
MV_AQI_Current
| summarize avg_aqi = avg(aqi) by district_id
| where avg_aqi >= 100
| join kind=leftouter (DimDemographics | where reference_year == 2024 | project district_id, population) on district_id
| summarize population_at_risk = sum(population)
```

---

## Page 6 — Ontology / Cross-Domain Insights

### Tile 6.1 — Traffic vs. AQI Correlation (Scatter)
**Title:** `Vehicle Count vs. AQI by District`  
```kql
let traffic = TrafficSignals_RT | where ingestion_time() > ago(5m) | summarize avg_vehicles = avg(vehicle_count) by district_id;
let env = EnvSensors_RT | where ingestion_time() > ago(5m) | summarize avg_aqi = avg(aqi) by district_id;
traffic | join kind=inner env on district_id
| join kind=leftouter (DimDistrict | project district_id, district_name, zone_type) on district_id
| project district_name, zone_type, avg_vehicles=round(avg_vehicles,0), avg_aqi=round(avg_aqi,1)
```
X-axis: `avg_vehicles`, Y-axis: `avg_aqi`, Color: `zone_type`

### Tile 6.2 — Equity: Response Time vs. SEI (Table)
**Title:** `Emergency Response Time by Socioeconomic Index`  
```kql
EmergencyDispatch_RT
| where ingestion_time() > ago(24h)
| summarize avg_response_sec = avg(dispatch_time_sec) by district_id
| join kind=leftouter (DimDistrict | project district_id, district_name) on district_id
| join kind=leftouter (DimDemographics | where reference_year == 2024 | project district_id, socioeconomic_index, population) on district_id
| project district_name, socioeconomic_index, avg_response_min=round(avg_response_sec/60,1), population
| order by socioeconomic_index asc
```

### Tile 6.3 — Utility + Citizen Service Correlation (Table)
**Title:** `Infrastructure Failures + Citizen Complaints`  
```kql
let anomalies = UtilityMeters_RT | where ingestion_time() > ago(1h) and anomaly_detected == true | summarize anomaly_count=count() by district_id;
let requests = ServiceRequests_RT | where ingestion_time() > ago(1h) | summarize request_count=count() by district_id;
anomalies | join kind=fullouter requests on district_id
| join kind=leftouter (DimDistrict | project district_id, district_name) on district_id
| project district_name, anomaly_count=coalesce(anomaly_count,0), request_count=coalesce(request_count,0),
  flag=iff(coalesce(anomaly_count,0)>0 and coalesce(request_count,0)>0,"⚠️ CORRELATED","Normal")
| order by anomaly_count desc
```
