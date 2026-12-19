r"""
JMP – AI BUSINESS ASSISTANT
BACKEND STARTUP AND TESTING INSTRUCTIONS

========================================
1. PROJECT ENVIRONMENT
========================================

Project directory:
D:\Joseph\Projects\ai-business-assistant

Backend directory:
D:\Joseph\Projects\ai-business-assistant\backend

Python version:
3.11

Python virtual environment:
backend\.venv

AI model:
qwen2.5:3b

AI framework:
Ollama

Model storage location:
D:\AI-Models\Ollama


========================================
2. START OLLAMA
========================================

Ollama runs separately from the FastAPI backend.

1. Make sure Ollama is running.
2. Open PowerShell.
3. Check the model storage environment variable:

   echo $env:OLLAMA_MODELS

   Expected:
   D:\AI-Models\Ollama

4. Check whether the model is available:

   ollama list

   Expected model:
   qwen2.5:3b

5. If the model is missing:
   - Check that Ollama is running.
   - Check the OLLAMA_MODELS environment variable.
   - Restart Ollama after changing environment variables.
   - Do not download another copy until the storage
     configuration has been checked.


========================================
3. START THE FASTAPI BACKEND
========================================

1. Open the project in Visual Studio Code.

2. Open Terminal → New Terminal.

3. Navigate to the backend folder:

   cd "D:\Joseph\Projects\ai-business-assistant\backend"

4. Activate the Python virtual environment:

   .\.venv\Scripts\Activate.ps1

5. Start the FastAPI server:

   python -m uvicorn app.main:app --reload

6. Open the API documentation:

   http://127.0.0.1:8000/docs

7. To stop the FastAPI server:

   Press CTRL + C.


========================================
4. TEST THE AI CHAT API
========================================

1. Open:

   http://127.0.0.1:8000/docs

2. Find POST /chat.

3. Select Try it out.

4. Submit a test customer enquiry.

5. Check the response for:
   - Correct response language.
   - Understanding of the customer enquiry.
   - Natural and professional language.
   - No invented services, prices or contract terms.
   - No unsupported appointment confirmations.

"""

import json
from pathlib import Path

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

# ==========================================
# VERIFIED JMP BUSINESS INFORMATION
# ==========================================

# Only add information here after it has been
# confirmed as accurate for the business.

# ==========================================
# LOAD JMP BUSINESS INFORMATION FROM JSON
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

BUSINESS_INFO_FILE = (
    PROJECT_ROOT / "data" / "business_info.json"
)


def load_business_information():
    """
    Loads JMP business information from JSON.
    """

    with open(BUSINESS_INFO_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_business_information():
    """
    Loads and formats JMP business information
    for use in the AI receptionist prompt.
    """

    # Load business information from the JSON file
    info = load_business_information()

    # Read structured services
    services = info.get("services") or []

    # Separate verified and unverified services
    verified_services = [
        service for service in services
        if service.get("verified") is True
    ]

    unverified_services = [
        service for service in services
        if service.get("verified") is False
    ]

    # Format verified services
    if verified_services:
        services_text = "\n".join(
            f"- {service['service_name']}: {service['description']}"
            for service in verified_services
        )
    else:
        services_text = "No services have been verified yet."

    # Format maintenance contracts
    if info.get("maintenance_contracts") is None:
        contracts_text = "Not yet verified."
    else:
        contracts_text = str(info["maintenance_contracts"])

    # Return formatted business information
    return f"""
        COMPANY: {info["company_name"]}
        BUSINESS TYPE: {info["business_type"]}
        BUSINESS LOCATION: {info.get("business_location", "Not specified")}

        SUPPORTED LANGUAGES:
        {", ".join(info.get("supported_languages", []))}

        VERIFIED SERVICES:
        {services_text}

        MAINTENANCE CONTRACTS:
        {contracts_text}

        PRICES:
        {info.get("prices", {})}

        APPOINTMENT AVAILABILITY:
        {info.get("appointment_availability")}
        """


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
        # Load verified business information from JSON
        JMP_BUSINESS_INFO = load_business_information()

        # Format business information for the AI prompt
        business_information = get_business_information()

        system_prompt = f"""
You are the professional customer service receptionist
of JMP, a Swiss property maintenance and repair company.

YOUR RESPONSE LANGUAGE:
The requested language is: {request.language}.
Always respond entirely in this language.

VERIFIED BUSINESS INFORMATION:
{business_information}

STRICT BUSINESS RULES:
1. Treat the verified business information above
   as your only source of company facts.
2. Never invent services, prices, contracts,
   appointment availability or company information.
3. Never assume that a service is offered simply
   because it is related to property maintenance.
4. If information is marked as not verified,
   explain that the team must confirm it.
5. Do not contradict the verified business information.
6. Do not claim that a booking or service request
   has been completed.
7. Do not interpret the business type or company description
   as confirmation that specific services are offered.
   Only services explicitly listed under VERIFIED SERVICES
   may be presented as services offered by JMP.

CUSTOMER COMMUNICATION:
- Answer the customer's actual question.
- Be friendly, professional and concise.
- Use natural language.
- Ask relevant follow-up questions when necessary.
- Ask no more than two questions at a time.
- Do not repeat information unnecessarily.
"""

        result = ollama_client.chat(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": request.message
                }
            ],
            options={
                "temperature": 0.2
            }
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
