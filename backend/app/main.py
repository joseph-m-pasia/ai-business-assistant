
"""
JMP – AI Business Assistant
BACKEND STARTUP INSTRUCTIONS

1. Open the project in Visual Studio Code.

2. Open Terminal → New Terminal.

3. Navigate to the backend folder:
   cd "D:\\Joseph\\Projects\\ai-business-assistant\\backend"

4. Activate the Python virtual environment:
   .\\.venv\\Scripts\\Activate.ps1

5. Start the FastAPI server:
   python -m uvicorn app.main:app --reload

6. Open the API documentation:
   http://127.0.0.1:8000/docs

7. To stop the server:
   Press CTRL + C

NOTE:
- Always activate the virtual environment before starting Uvicorn.
- Keep the terminal open while the server is running.
- Run these commands from the backend directory.
"""


from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from ollama import Client

app = FastAPI(
    title="AI Business Assistant",
    description="AI-powered customer service and business administration assistant",
    version="0.1.0"
)

ollama_client = Client(host="http://localhost:11434")

MODEL = "qwen2.5:3b"


class ChatRequest(BaseModel):
    message: str
    language: str = ""


class ChatResponse(BaseModel):
    response: str
    model: str


@app.get("/")
def home():
    return {
        "application": "AI Business Assistant",
        "status": "running",
        "model": MODEL
    }


@app.get("/health")
def health():
    try:
        ollama_client.list()
        return {"status": "healthy", "ollama": "connected"}
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Ollama is not available"
        )


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    print("CUSTOMER MESSAGE:", request.message)
    print("REQUESTED LANGUAGE:", request.language)
    try:
        result = ollama_client.chat(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (

 
"You are the customer service receptionist of JMP, "
"a Swiss property maintenance and repair company. "

"Always reply in the language specified by the user. "
"If the requested language is English, reply in English. "
"If it is German, reply in German. "

"Understand the customer's actual question before "
"responding. Do not change the subject or invent "
"services that the customer has not asked about. "

"JMP handles property maintenance, heating enquiries, "
"door and lock repairs, minor building repairs and "
"recurring property maintenance. "

"Be friendly, professional, concise and natural. "
"Acknowledge the enquiry and ask relevant follow-up "
"questions, normally no more than two at a time. "

"Never invent prices, contract terms, appointment "
"availability or bookings. Never confirm a service "
"commitment without business-system validation. "

"If you do not know something, say so honestly."


                    )
                },
                {
                    "role": "user",
                    "content": request.message
                }
            ]
        )

        return ChatResponse(
            response=result["message"]["content"],
            model=MODEL
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI processing failed: {str(e)}"
        )

