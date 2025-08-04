import json
from fastapi import APIRouter, HTTPException, Request
from models import QueryRequest, ChatResponse
from dependencies import db_manager, translator, templates
from utils import serialize_results

router = APIRouter()

@router.post("/query", response_model=ChatResponse)
async def query_database(request: QueryRequest):
    try:
        query_str = translator.generate_query(request.message, request.models)
        print(query_str)
        
        try:
            query_dict = json.loads(query_str)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail=f"Generated query is not valid JSON: {query_str}")

        db = db_manager.get_db(request.database)
        collection = db[request.collection]
        print(collection)
        results = list(collection.find(query_dict))
        
        serialized_results = serialize_results(results)
        
        template = templates.get_template("results.html")
        html_response = template.render(results=serialized_results, request=request)
        
        return ChatResponse(
            query=query_str,
            results=serialized_results,
            html=html_response
        )

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
