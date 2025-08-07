from fastapi import HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from query_generation import generate_query, generate_query_and_answers_response
import crud
import torch
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
import gc
import logging

# === Setup Logging ===
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# === Clear GPU cache early ===
gc.collect()
torch.cuda.empty_cache()

# === Load Encoder Model ===
encoder = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

# === Setup Qdrant Client ===
qdrant_client = QdrantClient("http://localhost:6333")


def get_advice(data: dict, db: Session):
    crop = data.get("crop")
    stage = data.get("stage")
    location = data.get("location")
    date = data.get("date")
    
    if not crop or not stage or not location:
        raise HTTPException(status_code=400, detail="Missing required fields")
    
    # --- Extract village code ---
    try:
        location_codes = [int(code.strip()) for code in location.split(",") if code.strip().isdigit()]
        village_code = location_codes[-1]
        data["village_code"] = village_code
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid village ID(s): {str(e)}")

    village_name = crud.get_village_name_by_code(db, village_code)

    logger.info(f"Request Received - Crop: {crop}, Stage: {stage}, Location: {location}, Date: {date}, Village: {village_name}")
    
    # --- Generate Query ---
    try:
        query_response = generate_query(data, db)
    except Exception as e:
        logger.error("Error in generate_query")
        raise HTTPException(status_code=500, detail=f"Query generation failed: {str(e)}")

    generated_questions = query_response.get("generated_questions", [])
    latitude = query_response.get("latitude")
    longitude = query_response.get("longitude")
    weather_data = query_response.get("weather_data")
    crop = query_response.get("crop")
    stage = query_response.get('stage')
    

    # --- Extract Weather Forecast ---
    forecast_list = weather_data.get("Forecast data", [])
    matched_day_data = next((entry for entry in forecast_list if entry["Date_time"].startswith(date)), None)

    if not matched_day_data:
        raise HTTPException(status_code=404, detail=f"No forecast found for date {date}")

    weather_data_specific = matched_day_data
    logger.info(f"Weather data for {date}: {weather_data_specific}")

    # --- Qdrant Search ---
    def search_qdrant_all_collections(query_text, top_k=5, threshold=0.5):
        torch.cuda.empty_cache()
        vector = encoder.encode(query_text).tolist()
        matched_results = []

        try:
            collections = qdrant_client.get_collections().collections
        except Exception as e:
            logger.error(f"Failed to fetch Qdrant collections: {e}")
            return None

        for col in collections:
            try:
                results = qdrant_client.search(
                    collection_name=col.name,
                    query_vector=vector,
                    limit=top_k
                )
                if results and results[0].score >= threshold:
                    matched_results.append({
                        "collection": col.name,
                        "score": results[0].score,
                        "text": results[0].payload.get("text", "No text found")
                    })
            except Exception as e:
                logger.warning(f"Skipping collection {col.name} due to error: {e}")
                continue

        if matched_results:
            best = sorted(matched_results, key=lambda x: x["score"], reverse=True)[0]
            return f"""
Found in collection: **{best['collection']}**
Score: {best['score']:.3f}
Answer: {best['text']}
"""
        return None

    # --- Ensure questions is list ---
    if not isinstance(generated_questions, list):
        generated_questions = [generated_questions] if generated_questions else []

    all_advice = []

    for query_text in generated_questions:
        query_text = str(query_text).strip()
        if not query_text:
            continue

        logger.info(f"Processing question: {query_text}")
        advice_result = search_qdrant_all_collections(query_text)

        if not advice_result:
            prompt_2 = f"""You are an agriculture assistant. Answer the following question in simple terms. Make sure to consider the weather details while generating your answer.
                    Question: {query_text}
                    crop Details: {crop}
                    crop Stage: {stage}
                    Weather Details: {weather_data_specific}
                    """

            advice_result = generate_query_and_answers_response(prompt_2)

        logger.info(f"Advice for '{query_text}': {advice_result}")
        all_advice.append({
            "question": query_text,
            "advice": advice_result
        })

    # --- Final Response ---
    return JSONResponse(content={
        "generated_questions": generated_questions,
        "crop": crop,
        "stage": stage,
        "location": location,
        "date": date,
        "latitude": latitude,
        "longitude": longitude,
        "village_name": village_name,
        "weather_data": weather_data_specific,
        "advice_list": all_advice
    })
