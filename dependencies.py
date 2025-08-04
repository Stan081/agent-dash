import os
import openai
from pymongo import MongoClient
from fastapi import HTTPException
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Core Classes ---
class MongoQueryTranslator:
    def __init__(self, api_key: str):
        try:
            self.client = openai.OpenAI(api_key=api_key)
        except Exception as e:
            raise RuntimeError(f"Failed to initialize OpenAI client: {e}")

    def generate_query(self, user_message: str, models: dict) -> str:
        """
        Uses OpenAI to generate a MongoDB query from natural language input.
        """
        prompt = f"""
        Given the following database models:
        {models}

        Translate this natural language query into a MongoDB query:
        '{user_message}'

        Return only the MongoDB query in a valid MongoDB query format. Do not include any other text or explanations.
        Ensure the query is valid and can be executed by MongoDB using the pymongo library.
        Format the data to be visually friendly rather than maintaining the original structure.
        Only return fields that are necessary for the query.
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a highly intelligent assistant that translates natural language into a robust, JSON formatted and executable MongoDB query compatible with pymongo library."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
            )
            return response.choices[0].message.content
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error calling OpenAI: {str(e)}")

class DatabaseManager:
    def __init__(self, uri: str):
        self.client = MongoClient(uri)

    def get_db(self, db_name: str):
        return self.client[db_name]

# --- Dependency Initialization ---
DB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable not set.")

db_manager = DatabaseManager(DB_URI)
translator = MongoQueryTranslator(OPENAI_API_KEY)
templates = Jinja2Templates(directory="templates")
