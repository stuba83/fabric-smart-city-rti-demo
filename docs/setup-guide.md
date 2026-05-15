# Setup Guide — Fabric Smart City RTI Demo

## Prerequisites

| Requirement | Details |
|---|---|
| Microsoft Fabric Capacity | F4 minimum (demo), F8+ recommended for parallel simulation |
| Fabric Workspace | Created and assigned to capacity |
| Python | 3.10+ for standalone simulators |
| Azure CLI | For Bicep deployment (optional) |
| Permissions | Workspace Admin or Member role |

---

## Step 1 — Fabric Workspace Setup

1. Go to [app.fabric.microsoft.com](https://app.fabric.microsoft.com)
2. Create a new Workspace named `SmartCity-Demo` (or your client's city name)
3. Assign it to your Fabric capacity

---

## Step 2 — Create the Lakehouse

1. Inside the workspace, click **+ New** → **Lakehouse**
2. Name it: `SmartCityLakehouse`
3. Note the Lakehouse path (visible in Properties panel):
   ```
   abfss://<workspace-id>@onelake.dfs.fabric.microsoft.com/<lakehouse-id>/
   ```

---

## Step 3 — Create the Eventhouse

1. Click **+ New** → **Eventhouse**
2. Name it: `SmartCityEventhouse`
3. Inside the Eventhouse, create a KQL Database named: `SmartCityDB`
4. Copy the **Query URI** (format: `https://<cluster>.kusto.fabric.microsoft.com`)

---

## Step 4 — Configure Eventstream (Optional — for production-like ingestion)

1. Click **+ New** → **Eventstream**
2. Name it: `SmartCity-Eventstream`
3. Add a **Custom App** source (generates connection strings for Python simulators)
4. Add destination: **Eventhouse** → `SmartCityDB`
5. See [`real-time/eventstream/eventstream_config.md`](../real-time/eventstream/eventstream_config.md) for mapping details

> **Note for demo:** The Fabric Notebook simulator writes directly to Eventhouse via KQL ingest, bypassing Eventstream. Eventstream is shown as the production pattern.

---

## Step 5 — Run Lakehouse Schema Notebooks

Upload and run in order inside Fabric Notebooks:

1. `lakehouse/notebooks/01_create_lakehouse_schema.ipynb`
   - Creates all fact and dimension tables as Delta tables in the Lakehouse
   
2. `lakehouse/notebooks/02_load_seed_data.ipynb`
   - Loads CSV seed data from `lakehouse/seed-data/` into dimension tables
   - Generates 2 years of historical analytical fact data for all 5 domains

---

## Step 6 — Create Eventhouse Tables

In the Eventhouse KQL Database, open the **Query** pane and run:

1. `real-time/kql/01_create_eventhouse_tables.kql` — creates all 10 RT tables
2. `real-time/kql/02_materialized_views.kql` — creates aggregation views
3. `real-time/kql/03_analytical_queries.kql` — creates saved queries for dashboards

---

## Step 7 — Start the RTI Simulator

Upload `real-time/notebooks/RTI_Simulator_Notebook.ipynb` to Fabric Notebooks.

Set the configuration cell at the top:
```python
EVENTHOUSE_URI = "https://<your-cluster>.kusto.fabric.microsoft.com"
EVENTHOUSE_DATABASE = "SmartCityDB"
CITY_NAME = "Ciudad Ejemplo"
NUM_DISTRICTS = 8
SIMULATION_INTERVAL_SECONDS = 5
```

Run all cells. The notebook will stream events indefinitely (stop manually when done).

---

## Step 8 — Build the Ontology Layer

Run `ontology/notebooks/Ontology_Builder.ipynb` to:
- Create cross-domain materialized views in KQL
- Generate the unified ontology query layer
- Validate joins between RTI data and Lakehouse dimensions

---

## Step 9 — Configure Real-Time Dashboard

Follow [`dashboards/real_time_dashboard.md`](../dashboards/real_time_dashboard.md) to:
1. Create a new Real-Time Dashboard in Fabric
2. Connect it to `SmartCityDB`
3. Add tiles for each domain (definitions provided)

---

## Estimated Setup Time

| Step | Time |
|---|---|
| Workspace + Lakehouse + Eventhouse | 15 min |
| Schema notebooks | 10 min |
| KQL table creation | 5 min |
| Seed data load (2 years historical) | 15-20 min |
| RTI Simulator start | 2 min |
| Dashboard configuration | 20 min |
| **Total** | **~1 hour** |

---

## Troubleshooting

**KQL ingest permission error:**
Ensure the Fabric Notebook identity has `Database Ingestor` role on `SmartCityDB`.

**Lakehouse Delta write error:**
Verify the Notebook is attached to the correct Lakehouse in the Notebook settings panel.

**Slow simulation:**
Reduce `NUM_DEVICES_PER_DOMAIN` to 20 and increase `SIMULATION_INTERVAL_SECONDS` to 10 on F4 capacity.
