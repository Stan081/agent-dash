from bson import ObjectId
from typing import List, Dict, Any

def serialize_results(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Serializes MongoDB results by converting ObjectId to string.
    """
    serialized = []
    for doc in results:
        if '_id' in doc and isinstance(doc['_id'], ObjectId):
            doc['_id'] = str(doc['_id'])
        serialized.append(doc)
    return serialized
