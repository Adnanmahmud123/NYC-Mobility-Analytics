# Optional integrations for NYC Mobility Analytics

These integrations are maintained on the \`integration-submissions\` branch so the completed Fabric project on \`main\` remains untouched.

## 1. Grafana + weather time-series

**Flow:** Open-Meteo API → scheduled GitHub Actions job → enriched weather point → InfluxDB v2 → Grafana.

1. Create an InfluxDB Cloud v2 account, organization, bucket named \`nyc_weather\`, and an API token with write permission.
2. In GitHub, open Settings → Secrets and variables → Actions and add:
   - \`INFLUX_URL\`
   - \`INFLUX_TOKEN\`
   - \`INFLUX_ORG\`
   - \`INFLUX_BUCKET\` (use \`nyc_weather\`)
3. Open Actions → NYC weather time-series ingestion → Run workflow. A successful run writes a point to InfluxDB. The schedule runs every 30 minutes.
4. Create a Grafana Cloud account and add InfluxDB as a data source using the same URL, organization, bucket, and read token. Copy its datasource UID.
5. Import \`grafana/grafana-dashboard.json\`, replace \`INFLUXDB_DATASOURCE_UID\` with the datasource UID, and save.
6. Show the GitHub Actions run, InfluxDB data, and Grafana dashboard in the silent demo video.

The job uses Open-Meteo's public forecast API and derives precipitation state and apparent-temperature delta as enrichment fields. The job does not require an API key.

## 2. Great Expectations + Telegram

**Flow:** Fabric Gold CSV exports → Great Expectations validation → Telegram \`/quality\` command → pass/fail report.

1. Export \`FactTaxiDaily\` and \`FactAirQualityDaily\` from the Fabric Warehouse as CSV files. Place them in the repository's local \`data\` folder (do not commit the data).
2. Install Python 3.10–3.14, then run:
   \`\`\`powershell
   py -3.12 -m venv .venv
   .\\.venv\\Scripts\\Activate.ps1
   python -m pip install -r integrations/requirements.txt
   \`\`\`
3. In Telegram, create a bot with BotFather and copy its token. Send the bot a message once, then find your numeric chat ID using the bot's updates API.
4. Set PowerShell environment variables:
   \`\`\`powershell
   $env:TELEGRAM_BOT_TOKEN="YOUR_BOT_TOKEN"
   $env:TELEGRAM_ALLOWED_CHAT_ID="YOUR_NUMERIC_CHAT_ID"
   $env:TAXI_CSV="data/FactTaxiDaily.csv"
   $env:AIR_QUALITY_CSV="data/FactAirQualityDaily.csv"
   \`\`\`
5. Start the bot:
   \`\`\`powershell
   python integrations/great_expectations/quality_bot.py
   \`\`\`
6. Send \`/quality\` to the bot. It validates the available datasets with Great Expectations, writes \`quality-report.json\`, and sends a concise pass/fail summary.
7. Record a silent video showing the running bot, the Telegram command, the returned report, and the JSON report file.

Only your configured chat ID is allowed to trigger validation. Do not publish bot tokens or chat credentials.

## 3. Power Automate + OneDrive + Gmail

**Flow:** Fabric Gold CSV → JSON export → Microsoft Graph upload to OneDrive → Power Automate cloud flow → Gmail email + mobile notification.

1. Register a public-client app in Microsoft Entra ID. Enable public client/device-code flow and add delegated Microsoft Graph permission \`Files.ReadWrite\`. Copy the Application (client) ID and Directory (tenant) ID.
2. Export \`FactTaxiDaily\` from the Fabric Warehouse as \`data/FactTaxiDaily.csv\`.
3. In OneDrive, create a folder named `NYC-Mobility-Exports` (or use the same name you set in `ONEDRIVE_FOLDER`). In PowerShell set:
   \`\`\`powershell
   $env:MS_CLIENT_ID="YOUR_ENTRA_APP_CLIENT_ID"
   $env:MS_TENANT_ID="YOUR_TENANT_ID_OR_common"
   $env:NYC_EXPORT_CSV="data/FactTaxiDaily.csv"
   $env:ONEDRIVE_FOLDER="NYC-Mobility-Exports"
   \`\`\`
4. Run:
   \`\`\`powershell
   python integrations/power_automate/export_and_upload.py
   \`\`\`
   Follow the device-login instructions in the terminal. The script writes a JSON file locally and uploads it to OneDrive through Microsoft Graph.
5. In Power Automate create an Automated cloud flow:
   - Trigger: OneDrive for Business — When a file is created (use the \`NYC-Mobility-Exports\` folder).
   - Action: OneDrive for Business — Get file content.
   - Action: Data Operations — Parse JSON. Use the uploaded file content and generate the schema from a sample JSON file.
   - Action: Gmail — Send an email. Subject: \`NYC Mobility data export — [generated date]\`. Body: include the generated date, record count, and the first few \`preview_rows\`.
   - Action: Notifications — Send me a mobile notification. Include the generated date and record count.
6. Turn on the flow and run the Python uploader again. Confirm the file appears in OneDrive, the flow run succeeds, the Gmail message arrives, and the mobile notification is received.
7. Record a silent video showing the upload, flow run history, email, and notification.

The Graph upload requires your own Microsoft sign-in and app registration. Never commit client secrets, access tokens, CSV exports, or personal data.

## Submission evidence

Create three separate public video links (Grafana, Great Expectations, Power Automate). Videos must have no voice narration. In the final email, include your full name and one block per integration with its name, video link, and a short note describing what works and any limitations.
