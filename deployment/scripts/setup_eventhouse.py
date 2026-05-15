"""
Smart City RTI Demo — Eventhouse Setup Script
Automates creation and configuration of KQL tables, materialized views,
and dimension data seeding in the Fabric Eventhouse.

Prerequisites:
    pip install azure-kusto-data azure-identity

Usage:
    python setup_eventhouse.py --uri <EVENTHOUSE_URI> --database SmartCityDB

Authentication:
    Uses DefaultAzureCredential (works with Azure CLI login, Managed Identity, etc.)
    Run: az login
    Then: az account set --subscription <YOUR_SUBSCRIPTION_ID>
"""

import argparse
import sys
import time
from pathlib import Path
from azure.kusto.data import KustoClient, KustoConnectionStringBuilder
from azure.identity import DefaultAzureCredential


# =============================================================================
# Configuration
# =============================================================================

# Path to KQL scripts relative to this script's location
SCRIPT_DIR = Path(__file__).parent.parent
KQL_SCRIPTS = [
    SCRIPT_DIR / "real-time" / "kql" / "01_create_eventhouse_tables.kql",
    SCRIPT_DIR / "real-time" / "kql" / "02_materialized_views.kql",
    SCRIPT_DIR / "ontology"  / "kql" / "ontology_joins.kql",
]


# =============================================================================
# Helpers
# =============================================================================

def get_client(uri: str) -> KustoClient:
    """Create a KustoClient using DefaultAzureCredential."""
    print(f"🔐 Authenticating with DefaultAzureCredential...")
    credential = DefaultAzureCredential()
    kcsb = KustoConnectionStringBuilder.with_azure_token_credential(uri, credential)
    return KustoClient(kcsb)


def run_kql_script(client: KustoClient, database: str, script_path: Path, dry_run: bool = False):
    """Execute a .kql script file, splitting on blank lines between commands."""
    print(f"\n📄 Running: {script_path.name}")
    
    if not script_path.exists():
        print(f"  ⚠️  File not found: {script_path}")
        return

    content = script_path.read_text(encoding="utf-8")
    
    # Split script into individual commands (separated by blank lines)
    # Skip comment-only blocks
    commands = []
    current_cmd = []
    
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("//") and not current_cmd:
            continue  # Skip leading comments
        if stripped == "" and current_cmd:
            cmd = "\n".join(current_cmd).strip()
            if cmd and not cmd.startswith("//"):
                commands.append(cmd)
            current_cmd = []
        else:
            if stripped:
                current_cmd.append(line)
    
    if current_cmd:
        cmd = "\n".join(current_cmd).strip()
        if cmd and not cmd.startswith("//"):
            commands.append(cmd)

    print(f"  Found {len(commands)} commands")
    
    success, skipped, errors = 0, 0, 0
    for i, cmd in enumerate(commands, 1):
        # Only run management commands (.create, .alter, etc.)
        first_line = cmd.split("\n")[0].strip()
        if not (first_line.startswith(".") or first_line.startswith("let ")):
            skipped += 1
            continue
        
        preview = first_line[:70] + ("..." if len(first_line) > 70 else "")
        
        if dry_run:
            print(f"  [{i:02d}] DRY RUN: {preview}")
            success += 1
            continue
        
        try:
            client.execute_mgmt(database, cmd)
            print(f"  [{i:02d}] ✅ {preview}")
            success += 1
            time.sleep(0.3)  # Rate limiting
        except Exception as e:
            error_msg = str(e)
            if "already exists" in error_msg.lower() or "EntityAlreadyExists" in error_msg:
                print(f"  [{i:02d}] ℹ️  Already exists (skipped): {preview}")
                skipped += 1
            else:
                print(f"  [{i:02d}] ❌ Error: {error_msg[:120]}")
                print(f"       Command: {preview}")
                errors += 1

    print(f"  → {success} succeeded, {skipped} skipped, {errors} errors")
    return errors == 0


def seed_dimension_tables(client: KustoClient, database: str, city_name: str, country: str, region: str):
    """Seed static dimension tables (DimDistrict, DimDemographics, DimDevice) with placeholder data."""
    print("\n🌱 Seeding dimension tables...")

    DISTRICTS = [
        ("D01", "Centro Histórico",     "HISTORIC",     3.2,  45000, 6.2, 9.9330, -84.0820),
        ("D02", "Zona Comercial Norte",  "COMMERCIAL",   5.1,  28000, 7.8, 9.9450, -84.0950),
        ("D03", "Barrio Industrial",     "INDUSTRIAL",   8.7,  12000, 4.1, 9.9180, -84.1100),
        ("D04", "Residencial Sur",       "RESIDENTIAL",  6.4,  67000, 5.5, 9.9100, -84.0850),
        ("D05", "Zona Universitaria",    "MIXED",        4.2,  38000, 6.9, 9.9360, -84.0700),
        ("D06", "Periferia Este",        "RESIDENTIAL", 12.1,  82000, 3.2, 9.9250, -84.0550),
        ("D07", "Puerto / Logística",    "INDUSTRIAL",   7.8,   9000, 4.8, 9.9050, -84.1200),
        ("D08", "Zona Verde / Parques",  "MIXED",        9.3,  21000, 7.1, 9.9480, -84.0800),
    ]

    # Build DimDistrict ingest
    district_csv = "\n".join(
        f"{did},{name},{zone},{area},{city_name},{region},{country},{lat},{lon},true,2023-01-01,9999-12-31"
        for did, name, zone, area, pop, sei, lat, lon in DISTRICTS
    )
    district_cmd = f"""
.ingest inline into table DimDistrict <|
{district_csv}
"""
    try:
        client.execute_mgmt(database, district_cmd)
        print(f"  ✅ DimDistrict: {len(DISTRICTS)} districts seeded")
    except Exception as e:
        print(f"  ⚠️  DimDistrict: {e}")

    # Build DimDemographics ingest
    demo_rows = []
    for did, _, _, _, pop, sei, _, _ in DISTRICTS:
        demo_rows.append(f"{did},2024,{pop},{round(pop/5.0,1)},22.5,64.5,13.0,{sei},{round(pop/3.5)},3.5,95.2,72.3,Municipal Census 2024 (Simulated)")
    demo_csv = "\n".join(demo_rows)
    demo_cmd = f"""
.ingest inline into table DimDemographics <|
{demo_csv}
"""
    try:
        client.execute_mgmt(database, demo_cmd)
        print(f"  ✅ DimDemographics: {len(DISTRICTS)} districts seeded")
    except Exception as e:
        print(f"  ⚠️  DimDemographics: {e}")


def verify_setup(client: KustoClient, database: str):
    """Run a quick verification query to confirm tables are ready."""
    print("\n🔍 Verifying setup...")
    verification_queries = [
        ("TrafficSignals_RT",  "Traffic table exists"),
        ("CameraAlerts_RT",    "Safety table exists"),
        ("UtilityMeters_RT",   "Utilities table exists"),
        ("EnvSensors_RT",      "Environment table exists"),
        ("ServiceRequests_RT", "Citizen services table exists"),
        ("DimDistrict",        "District dimension seeded"),
    ]

    all_ok = True
    for table, description in verification_queries:
        try:
            result = client.execute(database, f"{table} | count")
            row_count = result.primary_results[0][0]["Count"]
            print(f"  ✅ {description}: {row_count} rows")
        except Exception as e:
            print(f"  ❌ {description}: {e}")
            all_ok = False

    return all_ok


# =============================================================================
# Main
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="Smart City Eventhouse Setup")
    parser.add_argument("--uri",       required=True,                         help="Eventhouse query URI")
    parser.add_argument("--database",  default="SmartCityDB",                 help="KQL database name")
    parser.add_argument("--city",      default="Ciudad Ejemplo",              help="City name for seed data")
    parser.add_argument("--country",   default="[Client Country]",            help="Country name")
    parser.add_argument("--region",    default="[Client Region]",             help="Region name")
    parser.add_argument("--dry-run",   action="store_true",                   help="Parse scripts without executing")
    parser.add_argument("--skip-seed", action="store_true",                   help="Skip dimension table seeding")
    parser.add_argument("--verify-only", action="store_true",                 help="Only run verification")
    args = parser.parse_args()

    print("=" * 60)
    print("🏙️  Smart City Eventhouse Setup")
    print(f"   URI:      {args.uri}")
    print(f"   Database: {args.database}")
    print(f"   City:     {args.city}")
    print(f"   Dry run:  {args.dry_run}")
    print("=" * 60)

    client = get_client(args.uri)

    if args.verify_only:
        ok = verify_setup(client, args.database)
        sys.exit(0 if ok else 1)

    # Run KQL scripts
    all_ok = True
    for script_path in KQL_SCRIPTS:
        ok = run_kql_script(client, args.database, script_path, dry_run=args.dry_run)
        all_ok = all_ok and ok

    # Seed dimension tables
    if not args.skip_seed and not args.dry_run:
        seed_dimension_tables(client, args.database, args.city, args.country, args.region)

    # Verify
    if not args.dry_run:
        verify_setup(client, args.database)

    print("\n" + "=" * 60)
    if all_ok:
        print("✅ Eventhouse setup complete!")
        print(f"\nNext step: Run the RTI Simulator Notebook in Fabric.")
    else:
        print("⚠️  Setup completed with some errors. Check output above.")
    print("=" * 60)


if __name__ == "__main__":
    main()
