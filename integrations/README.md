# Optional Integrations for NYC Mobility Analytics

These integrations are maintained on the `integration-submissions` branch. The completed core Microsoft Fabric project on `main` remains unchanged.

## 1. Grafana + NYC Weather Time-Series

**Status: Implemented and tested**

**Data flow:** Open-Meteo API → scheduled GitHub Actions workflow → InfluxDB Cloud Serverless → Grafana dashboard.

### Implementation

1. The GitHub Actions workflow `NYC weather time-series ingestion` retrieves NYC weather data from the public Open-Meteo API.
2. The workflow enriches the weather data and writes time-series records to the InfluxDB Cloud Serverless bucket `nyc_weather`.
3. GitHub Actions runs the workflow on a schedule and also supports manual execution.
4. Grafana connects to InfluxDB and visualizes the weather measurements.

### Configuration

The GitHub repository uses these Actions secrets:

- `INFLUX_URL`
- `INFLUX_TOKEN`
- `INFLUX_ORG`
- `INFLUX_BUCKET`

The bucket name is `nyc_weather`.

### Verification

- The GitHub Actions workflow completed successfully.
- Weather records were written to InfluxDB.
- The Grafana data source connection was tested successfully.
- The dashboard displays temperature, humidity, wind speed, and precipitation.

**Grafana dashboard:**  
https://luckyrobin1609.grafana.net/dashboards/f/f4vvhg/?orgId=1

The weather source is Open-Meteo's public API and does not require an API key.

## 2. Great Expectations + Telegram Quality Bot

**Status: Implemented and tested**

**Data flow:** Fabric Gold CSV exports → Great Expectations validation → Telegram `/quality` command → validation report.

### Prerequisites

- Python 3.12
- Telegram account
- Telegram bot created using BotFather
- Fabric Gold CSV exports

### Dataset files

Place the exported CSV files in:

- `integrations/data/FactTaxiDaily.csv`
- `integrations/data/FactAirQualityDaily.csv`

### Installation

Run these commands from the repository root in PowerShell:

```powershell
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install -r integrations/requirements.txt
```

### Telegram configuration

Create a Telegram bot using BotFather. Obtain the bot token and your own numeric chat ID.

Set the environment variables in PowerShell:

```powershell
$env:TELEGRAM_BOT_TOKEN="YOUR_BOT_TOKEN"
$env:TELEGRAM_ALLOWED_CHAT_ID="YOUR_NUMERIC_CHAT_ID"
```

Do not publish these credentials.

### Run the integration

```powershell
python integrations/great_expectations/quality_bot.py
```

Open Telegram and send:

```text
/quality
```

The bot validates the datasets using Great Expectations, writes `quality-report.json` in the repository root, and sends a validation summary to the authorized Telegram chat.

### Verified results

- Taxi dataset: 7/7 checks passed; 7,519 rows.
- Air quality dataset: 2/2 checks passed; 31 rows.
- Overall validation result: PASS.
- Telegram `/quality` command successfully returned the report.
- Validation report is committed to this repository.

Only the configured Telegram chat ID is authorized to trigger validation.

## 3. Power Automate + OneDrive + Gmail

**Status: Planned — implementation and end-to-end testing not yet completed.**

**Intended data flow:** Fabric Gold CSV → JSON export → Microsoft Graph upload to OneDrive → Power Automate cloud flow → Gmail email and mobile notification.

The planned implementation includes:

1. Registering a public-client application in Microsoft Entra ID with delegated Microsoft Graph `Files.ReadWrite` permission.
2. Exporting `FactTaxiDaily` from the Fabric Warehouse.
3. Running `integrations/power_automate/export_and_upload.py` to authenticate and upload the generated JSON file to OneDrive.
4. Creating a Power Automate flow triggered by a new file in the OneDrive export folder.
5. Parsing the JSON and sending a Gmail email and mobile notification.
6. Testing the complete upload-to-notification workflow.

This integration must not be considered complete until the upload, cloud flow, email, and notification have all been tested successfully.

Never commit client secrets, access tokens, CSV exports, or personal data.

## Submission Evidence

Prepare separate silent demonstration videos for each completed integration.

Each video should show the actual implementation and successful test results. Do not claim an integration is complete if it has not been implemented and verified.

The final submission email should include:

- Full name: S.M. ADNAN MAHMUD
- Integration name
- Public video link
- Short explanation of implemented functionality and any limitations
