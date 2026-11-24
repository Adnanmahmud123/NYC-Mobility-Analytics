# NYC Mobility & Environmental Analytics

**An End-to-End Data Engineering and Business Intelligence Project using Microsoft Fabric**

## 1. Project Overview

NYC Mobility & Environmental Analytics is an end-to-end data engineering and analytics project built using Microsoft Fabric. It combines NYC Yellow Taxi trip data, PM2.5 air-quality measurements, foreign exchange rates, and economic indicators to support analysis of urban mobility, environmental conditions, and economic context.

The solution follows the Medallion Architecture (Bronze, Silver, and Gold) and brings together data ingestion, transformation, orchestration, warehousing, semantic modeling, and Power BI reporting.

## 2. Project Objectives

- Build an orchestrated end-to-end data engineering workflow.
- Ingest data from multiple external sources.
- Clean and transform raw datasets.
- Implement a scalable Medallion Architecture.
- Build analytical fact and dimension tables.
- Load curated data into a centralized SQL Data Warehouse.
- Develop a Direct Lake semantic model.
- Build an interactive Power BI dashboard.
- Maintain project definitions and code in GitHub.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Microsoft Fabric | Unified analytics platform |
| Fabric Lakehouse | Data storage across Bronze, Silver, and Gold layers |
| Fabric Notebooks | Data ingestion and transformation |
| Fabric Data Pipelines | Workflow orchestration |
| Python | Data processing and API ingestion |
| PySpark | Large-scale data transformation |
| SQL | Warehouse querying and analysis |
| Power BI | Interactive reporting |
| Direct Lake | Semantic model storage mode |
| GitHub | Version control and source backup |

## 4. Data Sources

- **NYC Yellow Taxi:** Trip records including pickup dates, locations, passenger counts, distances, and fare information.
- **OpenAQ:** PM2.5 air-quality measurements for environmental analysis.
- **European Central Bank (ECB):** Foreign exchange-rate data.
- **World Bank:** GDP indicators for economic context.
- **NYC Taxi Zone Lookup:** Taxi zone identifiers and location information for geographic analysis.

## 5. Data Architecture

The project follows the Medallion Architecture:

**Bronze → Silver → Gold → Data Warehouse → Semantic Model → Power BI Dashboard**

- **Bronze:** Ingest raw NYC Yellow Taxi, OpenAQ, ECB, World Bank, and NYC Taxi Zone lookup data.
- **Silver:** Clean and transform raw datasets, handle missing and invalid values according to transformation logic, and standardize data types.
- **Gold:** Create business-ready fact and dimension tables for reporting and analysis.

## 6. Gold Data Model

### Fact Tables

| Table | Description |
|---|---|
| FactTaxiDaily | Daily taxi activity, revenue, distance, passenger, and fare metrics |
| FactAirQualityDaily | Daily PM2.5 air-quality measurements |

### Dimension Tables

| Table | Description |
|---|---|
| DimDate | Calendar and date attributes |
| DimZone | NYC taxi zone information |
| DimFX | Foreign exchange rates |
| DimGDP | GDP economic indicators |
| DimYear | Year-based analytical dimension |

## 7. Data Warehouse

The project uses the Microsoft Fabric Warehouse **NYC_Mobility_Warehouse** for centralized analytical querying.

The warehouse tables and recorded row counts are:

| Table | Rows |
|---|---:|
| FactTaxiDaily | 7,519 |
| FactAirQualityDaily | 31 |
| DimDate | 33 |
| DimZone | 262 |
| DimFX | 7,137 |
| DimGDP | 66 |
| DimYear | 67 |

SQL views and queries support analytical use cases, including taxi revenue conversion between USD and EUR and taxi activity analysis.

## 8. Semantic Model

The Direct Lake semantic model, **NYC_Mobility_Analytics_Model**, connects the Gold analytical tables and dimensions to support interactive reporting.

Key measures include Total Revenue, Total Trips, Total Passengers, Average Fare, Average Trip Distance, Average Trip Duration, Total Distance, and Average PM2.5.

Average Fare is calculated as total revenue divided by total trips, providing a trip-weighted average:

`Average Fare = DIVIDE([Total Revenue], [Total Trips])`

## 9. Power BI Dashboard

**Dashboard Title:** NYC Mobility & Environmental Analytics Dashboard

The report includes five KPI cards: Total Revenue, Total Trips, Total Passengers, Average Fare, and Average PM2.5.

Analytical visuals include:

- Daily Revenue Trend
- Daily Trips Trend
- Trips by Borough
- Daily PM2.5 Trend
- Revenue by Month

Interactive slicers allow filtering by **Year, Month, Borough, and Zone**.

The report was checked in Reading View. KPI values and slicer interactions were verified, and selecting a borough in the borough visual was confirmed to cross-filter other visuals.

### Verified KPI values

The following values were recorded with report filters cleared:

| KPI | Value |
|---|---:|
| Total Revenue | 103,257,156.18 |
| Total Trips | 3,555,245 |
| Total Passengers | 3,212,911 |
| Average Fare | 29.04 |
| Average PM2.5 | 10.21 |

These values represent the verified report state at the time of documentation and may change after source refreshes or when filters are applied.

## 10. Pipeline Orchestration

The master Fabric Data Pipeline is `PL_NYC_Mobility_Master`. It coordinates 17 activities:

1. `Invoke_Taxi_Ingestion`
2. `Run_Taxi_Silver_Cleaning`
3. `Run_Gold_Taxi`
4. `Run_OpenAQ_Ingestion`
5. `Run_OpenAQ_Cleaning`
6. `Run_Gold_AirQuality`
7. `Run_ECB_FX_Ingestion`
8. `Run_ECB_FX_Cleaning`
9. `Run_Gold_FX`
10. `Run_WorldBank_GDP_Ingestion`
11. `Run_GDP_Cleaning`
12. `Run_Gold_GDP`
13. `Run_Taxi_Zone_Ingestion`
14. `Run_Taxi_Zone_Cleaning`
15. `Run_Gold_DimZone_Update`
16. `Run_Gold_DimYear`
17. `Invoke_Warehouse_Load`

Existing child pipelines:

- `PL_Ingest_NYC_Taxi`
- `PL_Load_Gold_To_Warehouse`

The master pipeline definition is maintained in this repository as a JSON source backup.

## 11. Repository Structure

The repository includes the master pipeline JSON definition, Fabric notebook files, SQL query examples, and this README.

```text
NYC-Mobility-Analytics/
├── README.md
├── pipeline-content.json
├── Fabric notebook files (.ipynb)
├── 01_TaxiRevenue_USD_EUR.sql
└── 02_DimFX_Latest_Records.sql
```

Refer to the repository file list for the exact notebook filenames.

## 12. SQL Examples

### Taxi Revenue Analysis

```sql
SELECT TOP 10 *
FROM dbo.vw_TaxiRevenue_USD_EUR
ORDER BY date;
```

### Latest Foreign Exchange Records

```sql
SELECT TOP 10 *
FROM dbo.DimFX
ORDER BY [date] DESC;
```

## 13. Data Quality and Validation

The project includes a dedicated Fabric notebook, `NB_16_Data_Quality_Validation.ipynb`, for data-quality checks. Checks include missing-value and record validation, taxi date coverage, invalid or negative fare checks, non-positive trip-distance checks, location identifier validation, and validation of transformed analytical tables.

Recorded taxi validation results:

| Check | Result |
|---|---:|
| Source/validation row count | 3,555,245 |
| Total revenue | 103,257,156.18 |
| Negative fare records detected | 36,708 |
| Non-positive distance records detected | 0 |
| Date coverage | 2025-12-31 to 2026-02-01 |

The negative-fare figure is a detected validation count; it should not be interpreted as proof that all such records were removed. The validation notebook was rerun successfully after correcting an obsolete pickup timestamp column reference.

## 14. Security and Deployment Notes

- API keys and credentials are excluded from the repository.
- Sensitive configuration values should be stored securely.
- Pipeline definitions reference existing Fabric workspace item IDs.
- Notebook and pipeline references must be verified before deployment.
- The pipeline JSON is a source-definition backup, not a standalone deployment executable.
- External API availability and data coverage may affect pipeline execution.

## 15. Project Status

Implemented components include multi-source data ingestion workflows; Bronze, Silver, and Gold data layers; analytical fact and dimension tables; the Fabric Data Warehouse; SQL analytical queries and views; a Direct Lake semantic model and DAX measures; an interactive Power BI dashboard with KPI cards and slicers; master pipeline orchestration with 17 activities; and GitHub source backups with a data-quality validation notebook.

## 16. Future Improvements

Potential future enhancements include automated data-quality monitoring and alerting, improved pipeline failure notifications, broader historical data coverage, additional environmental indicators, advanced forecasting and predictive analytics, and automated deployment and CI/CD.

## 17. Author

GitHub: [Adnanmahmud123](https://github.com/Adnanmahmud123)

Repository: [NYC-Mobility-Analytics](https://github.com/Adnanmahmud123/NYC-Mobility-Analytics)

---

*Built with Microsoft Fabric, Python, PySpark, SQL, and Power BI.*
