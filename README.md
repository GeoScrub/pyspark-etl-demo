# PySpark ETL Pipeline Demo

A full-stack demonstration application showcasing a PySpark ETL pipeline with real-time progress tracking in a React UI.

## Features

- **Backend**: FastAPI with PySpark for data processing
- **Frontend**: React + TypeScript + Vite + Tailwind CSS
- **Real-time Progress**: Live updates via polling mechanism
- **Docker Compose**: Single-command deployment
- **Simple Demo**: Realistic ETL workflow with visible progress

## Architecture

```
┌─────────────────┐         ┌──────────────────┐         ┌──────────────┐
│  React Frontend │ ◄─────► │  FastAPI Backend │ ◄─────► │   PySpark    │
│   (Port 5173)   │  HTTP   │   (Port 8000)    │         │  ETL Engine  │
└─────────────────┘         └──────────────────┘         └──────────────┘
```

## ETL Pipeline Steps

The demo ETL job processes data through four stages:

1. **Generate Sample Data** (0-20%)
   - Creates 10,000 sample CSV records
   - Fields: name, email, age, city, amount
   - Includes intentional duplicates and invalid data

2. **Clean Data** (20-50%)
   - Remove duplicate records
   - Validate email addresses (regex)
   - Filter ages to 18-100 range

3. **Transform Data** (50-80%)
   - Aggregate statistics by city
   - Calculate age group averages
   - Group data into age brackets (18-29, 30-39, etc.)

4. **Export to Parquet** (80-100%)
   - Save transformed data
   - Export city aggregations
   - Export age group statistics

Each step takes approximately 10-15 seconds to allow users to observe the progress in real-time.

## Quick Start

### Prerequisites

- Docker
- Docker Compose

### Running the Application

1. Clone the repository:
```bash
git clone <repository-url>
cd pyspark-etl-demo
```

2. Start the application:
```bash
docker-compose up --build
```

3. Access the application:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

4. Use the application:
   - Click "Start ETL Job" to begin processing
   - Watch real-time progress updates
   - View logs in the console output
   - Click "View Results" when complete to see summary statistics

### Stopping the Application

```bash
docker-compose down
```

To remove volumes as well:
```bash
docker-compose down -v
```

## API Endpoints

### POST /api/etl/start
Start a new ETL job.

**Response:**
```json
{
  "job_id": "uuid-string",
  "message": "ETL job started successfully"
}
```

### GET /api/etl/status/{job_id}
Get the current status of a job.

**Response:**
```json
{
  "job_id": "uuid-string",
  "status": "running",
  "progress": 45,
  "current_step": "Cleaning data",
  "logs": [
    "[12:34:56] Starting ETL job...",
    "[12:34:57] Generated 10000 records"
  ],
  "error": null,
  "results": null
}
```

### GET /api/etl/results/{job_id}
Get the results of a completed job.

**Response:**
```json
{
  "total_records": 9534,
  "city_stats": [
    {
      "city": "New York",
      "total_records": 1245,
      "avg_age": 45.3,
      "avg_amount": 2543.21
    }
  ],
  "age_group_stats": [
    {
      "age_group": "18-29",
      "total_records": 1823,
      "avg_amount": 2134.56
    }
  ]
}
```

## Development

### Backend Development

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
pyspark-etl-demo/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI application
│   │   ├── models.py            # Pydantic models
│   │   ├── etl_job.py           # PySpark ETL logic
│   │   └── job_manager.py       # Job state management
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ETLDashboard.tsx # Main dashboard
│   │   │   ├── ProgressBar.tsx  # Progress indicator
│   │   │   └── ResultsView.tsx  # Results modal
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── index.css
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── tsconfig.json
├── docker-compose.yml
└── README.md
```

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **PySpark**: Distributed data processing engine
- **Pydantic**: Data validation
- **Uvicorn**: ASGI server

### Frontend
- **React 18**: UI library
- **TypeScript**: Type-safe JavaScript
- **Vite**: Build tool
- **Tailwind CSS**: Utility-first CSS framework

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **Nginx**: Frontend web server

## Design Decisions

### In-Memory State Management
This demo uses in-memory storage for job state instead of Redis or a database. This keeps the setup simple for demonstration purposes. For production use, consider:
- Redis for distributed job state
- PostgreSQL for persistent storage
- Celery for task queue management

### Background Threading
Jobs run in background threads within the FastAPI process. For production:
- Use Celery workers for better scalability
- Implement proper job queue management
- Add job persistence and recovery

### Polling vs WebSockets
The frontend polls every 2 seconds for updates. For production:
- WebSockets for real-time updates
- Server-Sent Events (SSE) as an alternative
- GraphQL subscriptions

## Troubleshooting

### Backend won't start
- Ensure Java is installed (required for PySpark)
- Check port 8000 is not in use
- View logs: `docker-compose logs backend`

### Frontend won't connect
- Verify backend is running: http://localhost:8000
- Check CORS configuration in backend
- View logs: `docker-compose logs frontend`

### PySpark errors
- Increase Docker memory allocation (2GB minimum)
- Check Java version compatibility
- Review Spark logs in backend container

## License

MIT

## Contributing

Contributions welcome! Please feel free to submit a Pull Request.
