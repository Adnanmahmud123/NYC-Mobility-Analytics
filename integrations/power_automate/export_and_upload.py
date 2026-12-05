"""Export a compact NYC Gold-data JSON file and upload it to OneDrive via Microsoft Graph."""
import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import msal
import requests

INPUT_CSV = os.getenv("NYC_EXPORT_CSV", "data/FactTaxiDaily.csv")
CLIENT_ID = os.getenv("MS_CLIENT_ID")
TENANT_ID = os.getenv("MS_TENANT_ID", "common")
ONEDRIVE_FOLDER = os.getenv("ONEDRIVE_FOLDER", "NYC-Mobility-Exports")


def build_payload(csv_path):
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError(f"No data rows found in {csv_path}")

    payload = {
        "project": "NYC Mobility & Environmental Analytics",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_file": Path(csv_path).name,
        "record_count": len(rows),
        "preview_rows": rows[:10],
    }
    output_dir = Path("exports")
    output_dir.mkdir(exist_ok=True)
    filename = "nyc_mobility_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S") + ".json"
    output_path = output_dir / filename
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return output_path, filename, payload


def upload_to_onedrive(path, filename):
    if not CLIENT_ID:
        raise RuntimeError("Set MS_CLIENT_ID to your Microsoft Entra app's client ID.")

    app = msal.PublicClientApplication(
        CLIENT_ID,
        authority=f"https://login.microsoftonline.com/{TENANT_ID}",
    )
    flow = app.initiate_device_flow(scopes=["Files.ReadWrite"])
    if "user_code" not in flow:
        raise RuntimeError("Could not start Microsoft device login: " + str(flow))

    print(flow["message"])
    token_result = app.acquire_token_by_device_flow(flow)
    access_token = token_result.get("access_token")
    if not access_token:
        raise RuntimeError("Microsoft login failed: " + str(token_result.get("error_description")))

    safe_folder = ONEDRIVE_FOLDER.strip("/")
    graph_url = f"https://graph.microsoft.com/v1.0/me/drive/root:/{safe_folder}/{filename}:/content"
    with open(path, "rb") as file_handle:
        response = requests.put(
            graph_url,
            headers={"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"},
            data=file_handle,
            timeout=60,
        )
    response.raise_for_status()
    return response.json()


def main():
    output_path, filename, payload = build_payload(INPUT_CSV)
    uploaded = upload_to_onedrive(output_path, filename)
    print(json.dumps({
        "local_file": str(output_path),
        "uploaded_name": uploaded.get("name", filename),
        "web_url": uploaded.get("webUrl"),
        "records_in_file": payload["record_count"],
        "preview_rows": len(payload["preview_rows"]),
    }, indent=2))


if __name__ == "__main__":
    main()
