# test_advice.py
from fastapi.responses import JSONResponse
from fastapi import HTTPException

# Mock generate_query
def generate_query(data):
    return {
        "generated_questions": [
            "What is the soil moisture level?",
            "Has there been any pest activity in the last 7 days?"
        ],
        "latitude": 34.0522,
        "longitude": -118.2437,
        "weather_data": {
            "temperature": 18,
            "condition": "Cloudy",
            "wind_speed": 15
        }
    }

# Your get_advice function (with generate_query replaced by our mock)
def get_advice(data: dict):
    crop = data.get("crop")
    stage = data.get("stage")
    location = data.get("location")
    date = data.get("date")

    if not crop or not stage or not location:
        raise HTTPException(status_code=400, detail="Missing required fields")

    print(f"Received request -> Crop: {crop}, Stage: {stage}, Location: {location}, Date: {date}")

    try:
        query_response = generate_query(data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query generation failed: {e}")

    generated_questions = query_response.get("generated_questions", [])
    print(generated_questions)
    latitude = query_response.get("latitude")
    longitude = query_response.get("longitude")
    weather_data = query_response.get("weather_data")

    advice = (
        f"Given that your {crop.lower()} crop is at {stage.lower()} in {location} "
        f"with cloudy weather, a temperature of 18°C, and wind at 15 km/h, focus on pre-harvest management. "
        f"Monitor grain moisture content closely; aim for the optimal level recommended for your specific variety "
        f"and local storage practices to minimize post-harvest losses. With cloudy conditions, drying may be slower, "
        f"so consider using mechanical drying if available. Check for any signs of disease or pest infestations that "
        f"could affect grain quality before harvest. Ensure harvesting equipment is ready and calibrated to reduce grain "
        f"loss during the process. Plan your harvest schedule to coincide with predicted weather patterns, prioritizing "
        f"harvesting during drier periods if possible. Consider a pre-harvest desiccant application if appropriate for "
        f"your variety and conditions, following label instructions carefully."
    )

    return JSONResponse(content={
        "generated_questions": generated_questions,
        "advice": advice,
        "crop": crop,
        "stage": stage,
        "location": location,
        "date": date,
        "latitude": latitude,
        "longitude": longitude,
        "weather_data": weather_data
    })


if __name__ == "__main__":
    # Sample input
    test_data = {
        "crop": "Rice",
        "stage": "Tillering",
        "location": "Los Angeles",
        "date": "2025-08-04"
    }

    response = get_advice(test_data)
    print(response.body.decode())
