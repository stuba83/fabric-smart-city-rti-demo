# 🏙️ Fabric Smart City RTI Demo

A Microsoft Fabric Real-Time Intelligence (RTI) reference implementation simulating a smart city urban data platform. This demo covers five urban domains — combining **real-time telemetry**, **analytical lakehouse data**, and an **ontology layer** that unifies static, demographic, municipal, and streaming data.

> **Designed for:** Microsoft Fabric pre-sales demos, proof-of-concept workshops, and government customer engagements in Latin America and the Caribbean.

---

## 🏛️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        DATA SOURCES (Simulated)                     │
│                                                                     │
│  🚦 Traffic   💧 Utilities   📷 Public Safety   👤 Citizens   🌿 Env │
│  Sensors      Smart Meters   Camera Alerts       Service Reqs   Air │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
              ┌────────────▼────────────┐
              │   Microsoft Fabric      │
              │   Eventstream           │
              │  (Real-Time Ingestion)  │
              └────────────┬────────────┘
                           │
         ┌─────────────────▼──────────────────┐
         │         Eventhouse (KQL DB)         │
         │                                    │
         │  ┌──────────┐  ┌───────────────┐   │
         │  │ RTI      │  │  Materialized │   │
         │  │ Tables   │  │  Views (KQL)  │   │
         │  └──────────┘  └───────────────┘   │
         └─────────────────┬──────────────────┘
                           │
         ┌─────────────────▼──────────────────┐
         │        Lakehouse (Delta Lake)       │
         │         Star Schema per Domain      │
         │                                    │
         │  Fact Tables    Dimension Tables    │
         │  ─────────────  ─────────────────  │
         │  FactTraffic    DimLocation         │
         │  FactUtility    DimTime             │
         │  FactIncident   DimDevice           │
         │  FactService    DimDistrict         │
         │  FactEnv        DimDemographics     │
         └─────────────────┬──────────────────┘
                           │
         ┌─────────────────▼──────────────────┐
         │         Ontology Layer              │
         │    (KQL + Notebook + Definitions)   │
         │                                    │
         │  Static Analytics + Demographics   │
         │  + Municipal Systems + RTI Streams │
         └─────────────────┬──────────────────┘
                           │
         ┌─────────────────▼──────────────────┐
         │      Real-Time Dashboard (Fabric)   │
         │      Power BI Semantic Model        │
         └────────────────────────────────────┘
```

---

## 📁 Repository Structure

```
fabric-smart-city-rti-demo/
│
├── README.md                          # This file
├── docs/
│   ├── architecture.md                # Deep-dive architecture doc
│   ├── ontology.md                    # Ontology design and relationships
│   ├── domains.md                     # Domain definitions and KPIs
│   └── setup-guide.md                 # Step-by-step Fabric setup
│
├── lakehouse/
│   ├── schemas/                       # Star schema DDL per domain
│   │   ├── traffic_schema.sql
│   │   ├── utilities_schema.sql
│   │   ├── public_safety_schema.sql
│   │   ├── citizen_services_schema.sql
│   │   └── environment_schema.sql
│   ├── notebooks/
│   │   ├── 01_create_lakehouse_schema.ipynb
│   │   └── 02_load_seed_data.ipynb
│   └── seed-data/
│       ├── dim_location.csv
│       ├── dim_district.csv
│       ├── dim_device.csv
│       └── dim_demographics.csv
│
├── real-time/
│   ├── kql/
│   │   ├── 01_create_eventhouse_tables.kql
│   │   ├── 02_materialized_views.kql
│   │   └── 03_analytical_queries.kql
│   ├── notebooks/
│   │   └── RTI_Simulator_Notebook.ipynb    # Fabric Notebook: loop simulator
│   └── eventstream/
│       └── eventstream_config.md           # Eventstream setup instructions
│
├── simulators/
│   ├── traffic/
│   │   └── traffic_simulator.py
│   ├── utilities/
│   │   └── utilities_simulator.py
│   ├── public-safety/
│   │   └── public_safety_simulator.py
│   ├── citizen-services/
│   │   └── citizen_services_simulator.py
│   └── environment/
│       └── environment_simulator.py
│
├── ontology/
│   ├── definitions/
│   │   └── smart_city_ontology.json       # Ontology entity definitions
│   ├── kql/
│   │   └── ontology_joins.kql             # Cross-domain KQL joins
│   └── notebooks/
│       └── Ontology_Builder.ipynb         # Fabric Notebook: ontology assembly
│
├── dashboards/
│   └── real_time_dashboard.md             # Dashboard tile definitions
│
└── deployment/
    ├── bicep/
    │   └── fabric_workspace.bicep         # Fabric workspace deployment
    └── scripts/
        ├── setup_eventhouse.py            # Eventhouse provisioning script
        └── setup_lakehouse.py             # Lakehouse provisioning script
```

---

## 🌐 Urban Domains

| Domain | Real-Time Sources | Analytical Facts | Key KPIs |
|---|---|---|---|
| 🚦 **Traffic & Mobility** | Traffic signals, GPS fleet, speed sensors | FactTraffic, FactFleet | Avg travel time, signal efficiency, congestion index |
| 💧 **Utilities** | Smart water meters, energy sensors, waste fill sensors | FactUtility | Consumption per district, leak detection rate, waste collection efficiency |
| 📷 **Public Safety** | Camera alerts, incident reports, emergency dispatch | FactIncident | Response time, incident density by zone, false positive rate |
| 👤 **Citizen Services** | Service requests, permit submissions, complaint tickets | FactServiceRequest | Resolution time, digital adoption rate, service volume by type |
| 🌿 **Environment** | Air quality sensors, noise monitors, temperature | FactEnvironment | AQI by district, heat island index, noise compliance % |

---

## 🧠 Ontology Design

The ontology layer is the core differentiator of this architecture. It creates a **unified semantic graph** combining:

- **Static dimensions** — location, district boundaries, device registry, infrastructure assets
- **Demographic data** — population density, income levels, age distribution per district
- **Municipal system data** — permit records, budget allocation, maintenance schedules
- **Real-time streams** — live telemetry from all five domains via Eventhouse

```
DimDistrict ──────── Demographics
     │                    │
     │              Population Density
     │              Income Level
     │              Age Distribution
     │
     ├──── DimLocation (lat/lon, zone type)
     │
     ├──── DimDevice (sensors, cameras, meters)
     │         │
     │         └──── RTI Streams (Eventhouse)
     │                   ├── TrafficSignals_RT
     │                   ├── UtilityMeters_RT
     │                   ├── CameraAlerts_RT
     │                   ├── ServiceRequests_RT
     │                   └── EnvSensors_RT
     │
     └──── Analytical Facts (Lakehouse)
               ├── FactTraffic
               ├── FactUtility
               ├── FactIncident
               ├── FactServiceRequest
               └── FactEnvironment
```

See [`docs/ontology.md`](docs/ontology.md) for full entity definitions and relationship mappings.

---

## 🚀 Quick Start

### Prerequisites
- Microsoft Fabric capacity (F4 minimum for demo, F8+ recommended)
- Python 3.10+ (for standalone simulators)
- Fabric Workspace with Lakehouse and Eventhouse created

### Step 1 — Set up the Lakehouse
Run notebook [`lakehouse/notebooks/01_create_lakehouse_schema.ipynb`](lakehouse/notebooks/01_create_lakehouse_schema.ipynb) in your Fabric workspace to create all star schema tables.

### Step 2 — Load Seed Data
Run [`lakehouse/notebooks/02_load_seed_data.ipynb`](lakehouse/notebooks/02_load_seed_data.ipynb) to populate dimension tables with city placeholder data.

### Step 3 — Create Eventhouse Tables
Execute KQL scripts in [`real-time/kql/01_create_eventhouse_tables.kql`](real-time/kql/01_create_eventhouse_tables.kql) in your Eventhouse KQL database.

### Step 4 — Start Real-Time Simulation
Run [`real-time/notebooks/RTI_Simulator_Notebook.ipynb`](real-time/notebooks/RTI_Simulator_Notebook.ipynb) in Fabric — this runs all five domain simulators in parallel, streaming events into Eventhouse.

### Step 5 — Build the Ontology
Run [`ontology/notebooks/Ontology_Builder.ipynb`](ontology/notebooks/Ontology_Builder.ipynb) to create the cross-domain materialized views that power the unified data model.

### Step 6 — Explore Dashboards
Follow [`dashboards/real_time_dashboard.md`](dashboards/real_time_dashboard.md) to configure the Fabric Real-Time Dashboard.

---

## 🔧 Configuration

All simulators use a shared config. Create a file `config.py` in the `/simulators` root (not committed to repo):

```python
# simulators/config.py
CITY_NAME = "Ciudad Ejemplo"          # Replace with client city name
EVENTHOUSE_URI = "https://<your-cluster>.kusto.fabric.microsoft.com"
EVENTHOUSE_DATABASE = "SmartCityDB"
FABRIC_LAKEHOUSE_PATH = "abfss://<workspace>@onelake.dfs.fabric.microsoft.com/<lakehouse>/Tables"
NUM_DISTRICTS = 8
NUM_DEVICES_PER_DOMAIN = 50
SIMULATION_INTERVAL_SECONDS = 5
```

---

## 📊 Data Volume (Demo Scale)

| Domain | RT Events/min | Daily Analytical Rows | Eventhouse Tables |
|---|---|---|---|
| Traffic | ~600 | ~50,000 | 2 |
| Utilities | ~300 | ~20,000 | 2 |
| Public Safety | ~60 | ~5,000 | 3 |
| Citizen Services | ~30 | ~2,000 | 1 |
| Environment | ~240 | ~15,000 | 2 |
| **Total** | **~1,230** | **~92,000** | **10** |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Real-Time Ingestion | Microsoft Fabric Eventstream |
| Real-Time Storage & Query | Microsoft Fabric Eventhouse (KQL / Kusto) |
| Analytical Storage | Microsoft Fabric Lakehouse (Delta Lake) |
| Ontology & Integration | KQL Materialized Views + Fabric Notebooks |
| Visualization | Fabric Real-Time Dashboard + Power BI |
| Simulation | Python 3.10+ (azure-kusto-data, delta-spark) |
| Infrastructure as Code | Azure Bicep |

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🤝 Contributing

This is a demo repository maintained for Microsoft pre-sales and customer engagement purposes. Issues and pull requests are welcome.

---

*Built with Microsoft Fabric · Real-Time Intelligence · Eventhouse · Ontology*
