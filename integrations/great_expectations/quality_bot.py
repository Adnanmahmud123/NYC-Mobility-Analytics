"""Telegram-triggered Great Expectations validation for exported NYC Gold CSVs."""
import json
import os
import time
from pathlib import Path

import great_expectations as gx
import pandas as pd
import requests

DATASETS = {
    "taxi": os.getenv("TAXI_CSV", "integrations/data/FactTaxiDaily.csv"),
    "air_quality": os.getenv("AIR_QUALITY_CSV", "integrations/data/FactAirQualityDaily.csv"),
}


def validate_dataframe(name, df):
    context = gx.get_context(mode="ephemeral")
    source = context.data_sources.add_pandas("nyc_pandas")
    asset = source.add_dataframe_asset(name=name)
    batch_definition = asset.add_batch_definition_whole_dataframe("whole_table")
    batch = batch_definition.get_batch(batch_parameters={"dataframe": df})

    checks = [
        gx.expectations.ExpectTableRowCountToBeBetween(min_value=1),
    ]
    aliases = {
        "revenue": ["total_revenue", "revenue", "fare_amount"],
        "trips": ["total_trips", "trip_count", "trips"],
        "passengers": ["total_passengers", "passengers"],
        "pm25": ["pm25", "pm2_5", "average_pm25", "avg_pm25"],
    }
    normalized = {str(col).lower(): col for col in df.columns}

    # Check nulls on important date and metric columns when present.
    for candidate in ["date", "pickup_date", "total_revenue", "total_trips", "pm25", "average_pm25"]:
        actual = normalized.get(candidate)
        if actual is not None:
            checks.append(gx.expectations.ExpectColumnValuesToNotBeNull(column=actual))

    # Numeric business metrics must be non-negative. Negative taxi fares were
    # detected in the original validation notebook, so only aggregate Gold
    # measures are checked here; raw fare rows are not silently discarded.
    for metric, candidates in aliases.items():
        actual = next((normalized[c] for c in candidates if c in normalized), None)
        if actual is not None:
            checks.append(
                gx.expectations.ExpectColumnValuesToBeBetween(
                    column=actual, min_value=0, severity="warning"
                )
            )

    results = []
    for expectation in checks:
        result = batch.validate(expectation)
        results.append({
            "expectation": type(expectation).__name__,
            "success": bool(result.success),
            "details": str(result.result)[:500],
        })
    return results


def read_csv_safely(path):
    """Read exported CSVs with UTF-8 first, then Windows-1252 for Excel exports."""
    try:
        return pd.read_csv(path, encoding="utf-8-sig")
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding="cp1252")


def run_quality_report():
    report = {"project": "NYC Mobility Analytics", "datasets": {}, "success": True}
    for name, path in DATASETS.items():
        if not Path(path).exists():
            report["datasets"][name] = {"skipped": f"CSV not found: {path}"}
            report["success"] = False
            continue
        df = read_csv_safely(path)
        checks = validate_dataframe(name, df)
        dataset_success = all(item["success"] for item in checks)
        report["datasets"][name] = {
            "rows": int(len(df)),
            "columns": list(df.columns),
            "checks": checks,
            "success": dataset_success,
        }
        report["success"] = report["success"] and dataset_success

    Path("quality-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def telegram_send(token, chat_id, message):
    requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": message[:4000]},
        timeout=20,
    ).raise_for_status()


def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    allowed_chat = os.getenv("TELEGRAM_ALLOWED_CHAT_ID")
    if not token or not allowed_chat:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN and TELEGRAM_ALLOWED_CHAT_ID first.")

    api = f"https://api.telegram.org/bot{token}"
    offset = None
    print("Bot is running. Send /quality in Telegram.")
    while True:
        response = requests.get(
            f"{api}/getUpdates",
            params={"timeout": 25, "offset": offset},
            timeout=35,
        )
        response.raise_for_status()
        for update in response.json().get("result", []):
            offset = update["update_id"] + 1
            message = update.get("message", {})
            chat_id = str(message.get("chat", {}).get("id", ""))
            command = message.get("text", "").strip().split()[0].lower() if message.get("text") else ""
            if chat_id != str(allowed_chat):
                continue
            if command == "/quality":
                try:
                    report = run_quality_report()
                    lines = [
                        "NYC Mobility — Great Expectations report",
                        "Overall: " + ("PASS" if report["success"] else "CHECK FAILED"),
                    ]
                    for dataset, detail in report["datasets"].items():
                        if "checks" not in detail:
                            lines.append(f"{dataset}: SKIPPED ({detail['skipped']})")
                        else:
                            passed = sum(1 for check in detail["checks"] if check["success"])
                            lines.append(f"{dataset}: {passed}/{len(detail['checks'])} checks passed; rows={detail['rows']}")
                    telegram_send(token, chat_id, "\n".join(lines))
                except Exception as exc:
                    telegram_send(token, chat_id, "Quality validation error: " + str(exc)[:1000])
        time.sleep(1)


if __name__ == "__main__":
    main()
