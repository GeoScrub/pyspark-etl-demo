# Quick Start Guide

## One-Command Start

```bash
docker-compose up --build
```

Or use the helper script:

```bash
./start.sh
```

Or use Make:

```bash
make up
```

## Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Using the Demo

1. Open http://localhost:5173 in your browser
2. Click the **"Start ETL Job"** button
3. Watch the real-time progress bar (0-100%)
4. Monitor the logs in the console output area
5. When complete, click **"View Results"** to see:
   - Total records processed
   - City-based statistics (top 10 cities)
   - Age group breakdowns and averages

## What Happens During ETL?

The demo job processes 10,000 sample records through 4 stages:

1. **Generate** (0-20%): Create sample customer data
2. **Clean** (20-50%): Remove duplicates, validate emails, filter ages
3. **Transform** (50-80%): Calculate aggregations and statistics
4. **Export** (80-100%): Save to Parquet format

Total runtime: ~40-60 seconds

## Stopping the Application

```bash
docker-compose down
```

Or:

```bash
make down
```

## Troubleshooting

**Backend won't start?**
```bash
docker-compose logs backend
```

**Frontend won't load?**
```bash
docker-compose logs frontend
```

**Need to restart?**
```bash
make restart
```

## Project Structure

```
pyspark-etl-demo/
├── backend/          # FastAPI + PySpark
├── frontend/         # React + TypeScript
├── docker-compose.yml
└── README.md         # Full documentation
```

For detailed information, see [README.md](README.md).
