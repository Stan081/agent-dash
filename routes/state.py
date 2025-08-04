import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Optional

router = APIRouter()
DB_FILE = "db.json"

# Pydantic Models for state data
class ProjectConfig(BaseModel):
    projectName: str
    mongodbUri: str

class AppState(BaseModel):
    projectConfig: Optional[ProjectConfig] = None
    cardQueries: Dict[str, str] = Field(default_factory=dict)

# Helper functions to read/write from db.json
def read_db():
    try:
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        # If file doesn't exist or is empty/corrupt, return default state
        return {"projectConfig": None, "cardQueries": {}}

def write_db(data: dict):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=2)

@router.get("/api/state", response_model=AppState)
async def get_state():
    """Endpoint to get the current application state."""
    return read_db()

@router.post("/api/state")
async def save_state(state: AppState):
    """Endpoint to save the application state."""
    try:
        write_db(state.dict())
        return {"message": "State saved successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
