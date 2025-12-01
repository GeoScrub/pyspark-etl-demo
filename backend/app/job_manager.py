import threading
import uuid
from typing import Dict, Optional
from datetime import datetime
from .models import JobState, JobStatus
from .etl_job import PySparkETLJob


class JobManager:
    def __init__(self):
        self.jobs: Dict[str, JobState] = {}
        self.lock = threading.Lock()

    def create_job(self) -> str:
        """Create a new job and return its ID"""
        job_id = str(uuid.uuid4())

        with self.lock:
            self.jobs[job_id] = JobState(
                job_id=job_id,
                status=JobStatus.PENDING,
                progress=0,
                current_step="Initializing",
                logs=[]
            )

        return job_id

    def get_job_state(self, job_id: str) -> Optional[JobState]:
        """Get the current state of a job"""
        with self.lock:
            return self.jobs.get(job_id)

    def update_job(self, job_id: str, **kwargs):
        """Update job state"""
        with self.lock:
            if job_id in self.jobs:
                job = self.jobs[job_id]

                if "status" in kwargs:
                    job.status = kwargs["status"]
                if "progress" in kwargs:
                    job.progress = kwargs["progress"]
                if "step" in kwargs:
                    job.current_step = kwargs["step"]
                if "message" in kwargs:
                    job.logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] {kwargs['message']}")
                if "error" in kwargs:
                    job.error = kwargs["error"]
                if "results" in kwargs:
                    job.results = kwargs["results"]

    def start_job(self, job_id: str):
        """Start executing a job in a background thread"""
        def run_job():
            try:
                self.update_job(job_id, status=JobStatus.RUNNING, message="Starting ETL job...")

                def update_callback(**kwargs):
                    self.update_job(job_id, **kwargs)

                etl_job = PySparkETLJob(job_id, update_callback)
                results = etl_job.run()

                self.update_job(
                    job_id,
                    status=JobStatus.COMPLETED,
                    progress=100,
                    step="Completed",
                    message="ETL job completed successfully!",
                    results=results
                )

            except Exception as e:
                self.update_job(
                    job_id,
                    status=JobStatus.FAILED,
                    error=str(e),
                    message=f"Job failed: {str(e)}"
                )

        thread = threading.Thread(target=run_job, daemon=True)
        thread.start()


# Global job manager instance
job_manager = JobManager()
