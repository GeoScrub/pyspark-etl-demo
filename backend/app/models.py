from pydantic import BaseModel
from typing import Optional, List, Dict
from enum import Enum


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class JobState(BaseModel):
    job_id: str
    status: JobStatus
    progress: int
    current_step: str
    logs: List[str]
    error: Optional[str] = None
    results: Optional[Dict] = None


class StartJobResponse(BaseModel):
    job_id: str
    message: str
