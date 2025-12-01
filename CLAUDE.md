# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A full-stack demonstration of a PySpark ETL pipeline with real-time progress tracking. The system processes 10,000 sample records through four stages (Generate, Clean, Transform, Export) with live updates visible in a React UI.

**Tech Stack:**
- Backend: FastAPI + PySpark (Python 3.11)
- Frontend: React 18 + TypeScript + Vite + Tailwind CSS
- Infrastructure: Docker Compose

## Common Commands

### Running the Application

```bash
# Start all services (recommended)
docker-compose up --build

# Or using Make
make up

# Or using the helper script
./start.sh
```

Access points:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Development

**Backend (local development):**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend (local development):**
```bash
cd frontend
npm install
npm run dev        # Start dev server
npm run build      # Build for production
```

### Docker Management

```bash
make down          # Stop containers
make logs          # View logs
make clean         # Remove containers and volumes
make restart       # Restart services
```

### Troubleshooting

```bash
# View backend logs
docker-compose logs backend

# View frontend logs
docker-compose logs frontend

# View all logs in real-time
docker-compose logs -f
```

## Architecture

### High-Level Flow

```
React Frontend (polling) → FastAPI → JobManager → PySparkETLJob
                 ↑                       ↓
                 └─── updates state ─────┘
```

### Key Components

**Backend (`backend/app/`):**

1. **`main.py`**: FastAPI application with three endpoints:
   - `POST /api/etl/start` - Creates and starts a new ETL job
   - `GET /api/etl/status/{job_id}` - Returns current job state (polled by frontend)
   - `GET /api/etl/results/{job_id}` - Returns final results when completed

2. **`job_manager.py`**: Thread-safe in-memory job state manager
   - Stores all job states in a dict protected by threading.Lock
   - Creates jobs with UUID identifiers
   - Runs ETL jobs in background daemon threads
   - Provides callback mechanism for jobs to update their state

3. **`etl_job.py`**: PySpark ETL pipeline implementation
   - Initializes local Spark session (`master("local[*]")`)
   - Four stages with artificial delays (10-15s each) for demo visibility:
     - Generate: 10,000 CSV records with intentional duplicates/invalid data
     - Clean: Remove duplicates, validate emails (regex), filter ages 18-100
     - Transform: Aggregate by city and age groups
     - Export: Write to Parquet format in `/tmp/etl_output/{job_id}/`
   - Uses callback to update progress (0-100%) and logs

4. **`models.py`**: Pydantic models for API contracts
   - `JobStatus` enum: pending, running, completed, failed
   - `JobState`: Complete job state including progress, logs, results
   - `StartJobResponse`: Job creation response

**Frontend (`frontend/src/`):**

1. **`components/ETLDashboard.tsx`**: Main UI component
   - Polls backend every 2 seconds for job status updates
   - Manages polling lifecycle (starts on job creation, stops on completion/failure)
   - Auto-scrolls logs to bottom
   - Shows Start/Reset/View Results buttons based on job state

2. **`components/ProgressBar.tsx`**: Visual progress indicator (0-100%)

3. **`components/ResultsView.tsx`**: Modal displaying city stats and age group aggregations

### State Management Pattern

The architecture uses **in-memory state with background threads**:

1. Client calls `/api/etl/start`
2. `JobManager.create_job()` generates UUID and initializes `JobState`
3. `JobManager.start_job()` spawns daemon thread running `PySparkETLJob.run()`
4. ETL job calls `update_callback()` which calls `JobManager.update_job()`
5. `update_job()` acquires lock and updates in-memory state
6. Frontend polls `/api/etl/status/{job_id}` to read state
7. Thread completes and updates final status/results

**Important**: This is demo-level state management. For production:
- Use Redis/PostgreSQL for persistent state
- Use Celery/RQ for proper job queuing
- Replace polling with WebSockets/SSE

### ETL Pipeline Details

**Data Flow:**
```
generate_sample_data() → clean_data() → transform_data() → export_data()
        ↓                      ↓               ↓                ↓
    10,100 rows          ~9,500 rows      add age_group     3 Parquet files
```

**Progress Mapping:**
- 0-20%: Data generation (10k rows + 100 duplicates)
- 20-50%: Cleaning (dedup → email validation → age filter)
- 50-80%: Transformation (city aggregation → age grouping)
- 80-100%: Export (main data → city stats → age stats)

**Intentional Data Issues** (for demo):
- 5% invalid email addresses
- Ages outside 18-100 range
- 100 duplicate records

### CORS Configuration

Backend allows frontend at `http://localhost:5173` (hardcoded in `main.py:11`). When running frontend on different port, update `allow_origins` list.

## Dependencies

**Backend (`requirements.txt`):**
- fastapi==0.104.1
- uvicorn[standard]==0.24.0
- pydantic==2.5.0
- pyspark==3.5.0

**PySpark requires Java**: Dockerfile installs OpenJDK 21. Ensure `JAVA_HOME` is set for local development.

**Frontend (`package.json`):**
- React 18.2.0
- TypeScript 5.2.2
- Vite 5.0.8
- Tailwind CSS 3.3.6

## File Locations

**ETL Output**: Jobs write to `/tmp/etl_output/{job_id}/` with subdirectories:
- `transformed_data/` - Main dataset with age_group column
- `city_aggregations/` - City-level statistics
- `age_group_aggregations/` - Age bracket statistics

**Docker Volume**: `etl-output` volume mounts to `/tmp/etl_output` in backend container.

## Development Notes

### Adding New ETL Steps

1. Add step method to `PySparkETLJob` class
2. Update progress ranges (maintain 0-100 scale)
3. Call `self.update_progress(percentage, "Step description")`
4. Call `self.log("Log message")` for visibility
5. Add artificial delays (`time.sleep()`) if needed for demo

### Modifying API Endpoints

1. Update route in `main.py`
2. Update/create Pydantic models in `models.py`
3. Update frontend TypeScript interfaces in `ETLDashboard.tsx`
4. Update API_BASE constant if backend port changes

### Frontend State Updates

Frontend polling interval: 2 seconds (line 82 in `ETLDashboard.tsx`). Adjust for different responsiveness/load trade-offs.

### Testing the Pipeline

1. Start application with `docker-compose up --build`
2. Open http://localhost:5173
3. Click "Start ETL Job"
4. Observe progress bar and logs (total ~40-60 seconds)
5. Click "View Results" to see aggregations
6. Check Docker logs: `docker-compose logs backend -f`
7. Verify Parquet files in backend container: `docker exec pyspark-etl-backend ls -la /tmp/etl_output/{job_id}/`
