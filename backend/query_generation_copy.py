import requests
import torch
import os
from fastapi import HTTPException, APIRouter, Depends
from transformers import AutoTokenizer, AutoModelForCausalLM
from sqlalchemy.orm import Session
import crud  # your custom DB logic
from database import get_db

router = APIRouter()

# === Model configuration ===
MODEL_NAME = "deepseek-ai/deepseek-llm-7b-chat"
MODEL_PATH = "./models/deepseek"

def is_valid_model(path):
    """Check if path contains a valid HF config.json."""
    config_path = os.path.join(path, "config.json")
    return os.path.exists(config_path) and os.path.getsize(config_path) > 0

if is_valid_model(MODEL_PATH):
    print(f"[✓] Loading model from local path: {MODEL_PATH}")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL_PATH, local_files_only=True)
else:
    print("[!] Local model missing or invalid. Downloading from Hugging Face...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, cache_dir=MODEL_PATH)
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, cache_dir=MODEL_PATH)
    print(f"[✓] Model downloaded to {MODEL_PATH}")

model.eval()
print("[✓] DeepSeek model ready.")


# === Function to generate question list from prompt ===
def generate_query_response(prompt: str) -> list:
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True)
    outputs = model.generate(
        **inputs,
        max_new_tokens=512,
        temperature=0.7,
        top_p=0.9,
        do_sample=True,
        num_return_sequences=1
    )
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)

    # Extract only lines that are questions
    lines = response.split("\n")
    questions = [line.lstrip("-•0123456789. ").strip() for line in lines if "?" in line]
    return questions


# === Main function to get village lat/lon, weather, and generate questions ===
def generate_query(data: dict, db: Session):
    crop = data.get("crop")
    stage = data.get("stage")
    location = data.get("location")  # This is the village code
    date = data.get("date")

    if not crop or not stage or not location:
        raise HTTPException(status_code=400, detail="Missing required fields")

    # Step 1: Convert village code → village name
    village_name = crud.get_village_name_by_code(db, location)
    if not village_name:
        raise HTTPException(status_code=404, detail="Village code not found")

    # Step 2: Get lat/lon by village name
    result = crud.get_lat_lon_by_village_name(db, village_name)
    if not result:
        raise HTTPException(status_code=404, detail="Village not found")

    latitude = result["latitude"]
    longitude = result["longitude"]

    # Step 3: Fetch weather from Niruthi API
    niruthi_url = f"https://gfsapiserver.apps.niruthi.com/interpolate?lat={latitude}&lon={longitude}"
    niruthi_response = requests.get(niruthi_url)

    if niruthi_response.status_code != 200:
        raise HTTPException(status_code=500, detail="Niruthi API failed")

    weather_data = niruthi_response.json()
    print("[✓] Niruthi API Response:", weather_data)

    # Step 4: Build prompt for DeepSeek
    prompt = f"""
    You are an agriculture expert AI assistant.

    Based on the following inputs, generate a list of relevant, intelligent questions a farmer or agronomist might ask to make decisions. These should be in English, and should be based on risks, crop stage, weather, and agronomic needs.

    Inputs:
    - Crop: {crop}
    - Stage: {stage}
    - Village: {village_name}
    - Date: {date}
    - Weather Forecast: {weather_data}

    Output:
    - A list of 8-10 questions that relate to irrigation, pest risk, fertilizer needs, crop health, or actions a farmer should consider.
    """

    generated_questions = generate_query_response(prompt)

    return {
        "village": village_name,
        "latitude": latitude,
        "longitude": longitude,
        "weather_data": weather_data,
        "generated_questions": generated_questions
    }


# === FastAPI Endpoint ===
@router.post("/generate-query")
def generate_query_api(data: dict, db: Session = Depends(get_db)):
    return generate_query(data, db)


#  python3.10 -m uvicorn main:app --reload --port 8000