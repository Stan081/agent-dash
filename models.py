from pydantic import BaseModel
from typing import List, Dict, Any

class QueryRequest(BaseModel):
    message: str
    database: str
    collection: str
    models: Dict[str, Any]

class ChatResponse(BaseModel):
    query: str
    results: List[Dict[str, Any]]
    html: str
