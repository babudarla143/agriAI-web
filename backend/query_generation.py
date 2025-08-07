import requests
import torch
import os
from fastapi import HTTPException
from transformers import AutoTokenizer, AutoModelForCausalLM
from sqlalchemy.orm import Session
import crud  # your custom DB logic
from fastapi import APIRouter, Depends
from database import get_db
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

# === Model configuration ===

MODEL_NAME = "deepseek-ai/deepseek-llm-7b-chat"
MODEL_PATH = "/home/haribabuaiml/bmgf_ai/backend/models/deepseek/models--deepseek-ai--deepseek-llm-7b-chat/snapshots/afbda8b347ec881666061fa67447046fc5164ec8"

def is_valid_model(path):
    """Check if path contains a valid HF config.json."""
    config_path = os.path.join(path, "config.json")
    return os.path.exists(config_path) and os.path.getsize(config_path) > 0

if is_valid_model(MODEL_PATH):
    print(f" Loading 4-bit quantized model from local path: {MODEL_PATH}")

    # Load tokenizer from local path
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, local_files_only=True, trust_remote_code=True)

    # Define BitsAndBytes config for 4-bit loading
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16  # or torch.bfloat16 if supported
    )

    # Load model with 4-bit quantization from local path
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_PATH,
        local_files_only=True,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True
    )
else:
    raise RuntimeError(f"[!] Model not found or invalid at path: {MODEL_PATH}")

model.eval()
print("DeepSeek model (4-bit) loaded and ready.")


# === Function to generate question list from prompt ===
# # === Function to generate question list from prompt ===
# def generate_query_response(prompt: str) -> list:
#     import torch

#     device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
#     model.to(device)
    
#     # ⬇Clear cache before generating to prevent OOM
#     torch.cuda.empty_cache()

#     inputs = tokenizer(prompt, return_tensors="pt", truncation=True).to(device)

#     try:
#         with torch.no_grad():
#             outputs = model.generate(
#                 **inputs,
#                 max_new_tokens=512,
#                 temperature=0.7,
#                 top_p=0.9,
#                 do_sample=True,
#                 num_return_sequences=1,
#                 pad_token_id=tokenizer.eos_token_id
#             )

#         # ⬇ Clear cache after generating to free memory
#         torch.cuda.empty_cache()

#         response = tokenizer.decode(outputs[0], skip_special_tokens=True)

#         lines = response.split("\n")
#         questions = [line.lstrip("-•0123456789. ").strip() for line in lines if "?" in line]
#         return questions

#     except RuntimeError as e:
#         # Optional: log the exact CUDA error
#         print("CUDA error:", str(e))
#         torch.cuda.empty_cache()
#         raise HTTPException(status_code=500, detail="Model generation failed due to memory issues.")


def generate_query_and_answers_response(prompt: str) -> list:
    torch.cuda.empty_cache()

    inputs = tokenizer(prompt, return_tensors="pt", truncation=True).to(model.device)  # use model.device

    try:
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=512,
                temperature=0.7,
                top_p=0.9,
                do_sample=True,
                num_return_sequences=1,
                pad_token_id=tokenizer.eos_token_id
            )

        torch.cuda.empty_cache()

        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        lines = response.split("\n")
        questions = [line.lstrip("-•0123456789. ").strip() for line in lines if "?" in line]
        return questions

    except RuntimeError as e:
        print("CUDA error:", str(e))
        torch.cuda.empty_cache()
        raise HTTPException(status_code=500, detail="Model generation failed due to memory issues.")



# === Main function to get village lat/lon, weather, and generate questions ===
def generate_query(data: dict, db: Session):
    crop = data.get("crop")
    stage = data.get("stage")
    location = data.get("location")
    date = data.get("date")
    village_code = data.get("village_code") 


    print("=== [generate_query] Inputs received ===")
    print("Crop:", crop)
    print("Stage:", stage)
    print("Location:", location)
    print("Date:", date)
    print("village_code:", village_code)

    if not crop or not stage or not location:
        raise HTTPException(status_code=400, detail="Missing required fields")
    print("\nasdfgjkl;lkhfdsasgjklksasdgjl;;lhgfdsasghjkl")
    # === Extract last village code ===
    # try:
    #     # extract last village ID from the list
    #     village_codes = [int(code.strip()) for code in location.split(",") if code.strip().isdigit()]
    #     print("village_code :",village_code)
    #     if not village_codes:
    #         raise ValueError("No valid village IDs found in location string.")
    #     village_code = village_codes[-1]  # <- only use this integer
    #     print("village code   @2:", village_code)
    # except Exception as e:
    #     raise HTTPException(status_code=400, detail=f"Invalid location format: {e}")

    # === Fetch village name ===
    village_name = crud.get_village_name_by_code(db, village_code)
    if not village_name:
        raise HTTPException(status_code=404, detail=f"No village found with ID {village_code}")

    # === Get lat/lon for that village ===
    lat_lon_result = crud.get_lat_lon_by_village_name(db, village_name)
    if not lat_lon_result:
        raise HTTPException(status_code=404, detail="Coordinates not found for village")

    latitude = lat_lon_result["latitude"]
    longitude = lat_lon_result["longitude"]
    print("tring to excute the weather api")
    # === Fetch weather from Niruthi API ===
    niruthi_url = f"https://gfsapiserver.apps.niruthi.com/interpolate?lat={latitude}&lon={longitude}"
    niruthi_response = requests.get(niruthi_url)
    
    if niruthi_response.status_code != 200:
        raise HTTPException(status_code=500, detail="Failed to fetch weather from Niruthi API")

    weather_data = niruthi_response.json()
    # print("[✓] Full Niruthi API Response:", weather_data)

    # Filter forecast data for the specified date
    forecast_list = weather_data.get("Forecast data", [])
    matched_day_data = None

    for entry in forecast_list:
        if entry["Date_time"].startswith(date):  # Match just the YYYY-MM-DD part
            matched_day_data = entry
            # print("\ndate matched \n:",matched_day_data)
            break

    if not matched_day_data:
        raise HTTPException(status_code=404, detail=f"No forecast found for date {date}")

    # Overwrite weather_data with the one-day data
    weather_data_specific = matched_day_data
    print(f"[✓] \nWeather for {date}:", weather_data_specific)

    print("generating the queries................................................................!")
    # === Build prompt ===
    prompt = f"""
    You are an agriculture expert AI assistant.

    Based on the following inputs, generate a list of relevant, intelligent questions a farmer or agronomist might ask to make decisions. These should be in English, and should be based on risks, crop stage, weather, and agronomic needs.

    Inputs:
    - Crop: {crop}
    - Stage: {stage}
    - Location: {location}
    - Date: {date}
    - Weather Forecast: {weather_data_specific}

    Output:
    - A list of 2-3 questions that relate to irrigation, pest risk, fertilizer needs, crop health, or actions a farmer should consider highly recommnad.
    """

    generated_questions = generate_query_and_answers_response(prompt)

    return {
        "village": village_name,
        "crop": crop,
        "stage":stage,
        "latitude": latitude,
        "longitude": longitude,
        "weather_data": weather_data,
        "generated_questions": generated_questions
    }
