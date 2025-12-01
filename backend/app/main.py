from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .models import StartJobResponse, JobState
from .job_manager import job_manager

app = FastAPI(title="PySpark ETL API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "PySpark ETL API is running"}


@app.post("/api/etl/start", response_model=StartJobResponse)
def start_etl_job():
    """Start a new ETL job"""
    job_id = job_manager.create_job()
    job_manager.start_job(job_id)

    return StartJobResponse(
        job_id=job_id,
        message="ETL job started successfully"
    )


@app.get("/api/etl/status/{job_id}", response_model=JobState)
def get_job_status(job_id: str):
    """Get the current status of an ETL job"""
    job_state = job_manager.get_job_state(job_id)

    if not job_state:
        raise HTTPException(status_code=404, detail="Job not found")

    return job_state


@app.get("/api/etl/results/{job_id}")
def get_job_results(job_id: str):
    """Get the results of a completed ETL job"""
    job_state = job_manager.get_job_state(job_id)

    if not job_state:
        raise HTTPException(status_code=404, detail="Job not found")

    if job_state.status != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Job is not completed yet. Current status: {job_state.status}"
        )

    if not job_state.results:
        raise HTTPException(status_code=404, detail="No results available")

    return job_state.results
