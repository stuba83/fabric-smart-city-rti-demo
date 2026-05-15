# Eventstream Configuration Guide

## Overview

The Eventstream is the **production ingestion pattern** for this architecture. In the demo, the Fabric Notebook simulator writes directly to Eventhouse via the KQL management API. For a production deployment or a more realistic demo, Eventstream sits between the simulators and the Eventhouse.

```
Python Simulators ──→ Eventstream ──→ Eventhouse (SmartCityDB)
                                    └──→ Lakehouse (raw landing zone)
```

---

## Step-by-Step: Create the Eventstream

### 1. Create the Eventstream item
1. In your Fabric Workspace, click **+ New** → **Eventstream**
2. Name it: `SmartCity-Eventstream`

### 2. Add Source — Custom App (for Python simulators)
1. Click **+ Add source** → **Custom App**
2. Name the source: `CitySimulators`
3. Fabric will generate:
   - **Event Hub connection string** (primary key)
   - **Event Hub namespace** endpoint
4. Copy these values — you'll add them to the simulator `config.py`

### 3. Configure the Simulator to use Eventstream

Update `simulators/config.py`:
```python
# Eventstream endpoint (from Custom App source)
EVENTSTREAM_CONNECTION_STRING = "Endpoint=sb://<namespace>.servicebus.windows.net/;SharedAccessKeyName=..."
EVENTSTREAM_EVENTHUB_NAME = "es_<your-eventstream-id>"

# Set ingestion mode: "direct" (KQL) or "eventstream"
INGESTION_MODE = "eventstream"
```

### 4. Add Destination — Eventhouse
1. Click **+ Add destination** → **Eventhouse**
2. Select your Eventhouse: `SmartCityEventhouse`
3. Select database: `SmartCityDB`

### 5. Table Mapping

For each domain, configure a separate **stream** → **table** mapping:

| Stream | Destination Table | Notes |
|---|---|---|
| Traffic signals | `TrafficSignals_RT` | Filter: `event_type == "traffic_signal"` |
| Fleet GPS | `FleetGPS_RT` | Filter: `event_type == "fleet_gps"` |
| Utility meters | `UtilityMeters_RT` | Filter: `event_type == "utility_meter"` |
| Waste bins | `WasteBins_RT` | Filter: `event_type == "waste_bin"` |
| Camera alerts | `CameraAlerts_RT` | Filter: `event_type == "camera_alert"` |
| Emergency dispatch | `EmergencyDispatch_RT` | Filter: `event_type == "emergency"` |
| Service requests | `ServiceRequests_RT` | Filter: `event_type == "service_request"` |
| Env sensors | `EnvSensors_RT` | Filter: `event_type == "env_sensor"` |

### 6. Eventstream Transformations (optional, production pattern)

You can add these operators in the Eventstream canvas:
- **Filter** — drop events where `confidence_score < 0.3` (camera alerts)
- **Aggregate** — 1-minute traffic signal aggregation before landing in KQL
- **Expand** — flatten nested JSON fields from device payloads
- **Manage fields** — rename/reorder columns to match KQL table schema

---

## Event Schema (JSON payload from simulators)

All simulators emit JSON with a common envelope:

```json
{
  "event_type": "camera_alert",
  "timestamp": "2025-05-14T14:32:10.123Z",
  "device_id": "CAM-D01-003",
  "district_id": "D01",
  "domain": "SAFETY",
  "payload": {
    "alert_type": "CROWD_DENSITY",
    "severity": "HIGH",
    "confidence_score": 0.87,
    "object_count": 45,
    "location_lat": 9.9330,
    "location_lon": -84.0820,
    "alert_acknowledged": false,
    "response_dispatched": false,
    "false_positive": false
  }
}
```

---

## Latency Expectations

| Mode | Latency | Use case |
|---|---|---|
| Direct KQL ingest (notebook) | 5-30 seconds | Demo / development |
| Eventstream → Eventhouse | < 2 seconds | Production / realistic demo |
| Eventstream with transforms | 2-10 seconds | Production with enrichment |

---

## Monitoring the Eventstream

In the Eventstream canvas, you can see:
- **Data preview** — live event preview at each node
- **Metrics** — events/sec, latency, errors
- **Activity log** — ingestion history

For production monitoring, connect Eventstream diagnostics to the **Log Analytics Workspace** deployed in the Bicep template.
