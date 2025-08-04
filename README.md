# MongoDB Chatbot

A chatbot application that translates natural language queries into MongoDB queries using OpenAI's API and returns results in a user-friendly HTML format.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file with your OpenAI API key:
```
OPENAI_API_KEY=your_api_key_here
MONGODB_URI=mongodb://localhost:27017
```

3. Run the application:
```bash
uvicorn main:app --reload
```

## Features

- Natural language query processing using OpenAI
- MongoDB query generation
- HTML formatted results
- Interactive chat interface
