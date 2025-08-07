from fastapi import HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from query_generation import generate_query  # Uses DeepSeek to generate questions

def get_advice(data: dict, db: Session):
    crop = data.get("crop")
    stage = data.get("stage")
    location = data.get("location")
    date = data.get("date")
    village_lat_lon = data.get("villageLatLon")  # e.g., [lat, lon]
    village_name = data.get("villageName")  # NEW: village name from frontend

    if not crop or not stage or not location:
        raise HTTPException(status_code=400, detail="Missing required fields")

    # Logging the inputs
    print(f"Received request -> Crop: {crop}, Stage: {stage}, Location: {location}, Date: {date}, Village Name: {village_name}, Village Lat/Lon: {village_lat_lon}")

    # Call DeepSeek question generator
    try:
        query_response = generate_query(data, db)  # pass db explicitly
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query generation failed: {str(e)}")

    # Extract data from DeepSeek response
    generated_questions = query_response.get("generated_questions", [])
    latitude = query_response.get("latitude")
    longitude = query_response.get("longitude")
    weather_data = query_response.get("weather_data")

    # Advice section (static for now — can be AI generated later)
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
        "weather_data": weather_data,
        "village_name": village_name,  # NEW: Added
        "village_lat": village_lat_lon[0] if village_lat_lon else None,  # NEW: Added
        "village_lon": village_lat_lon[1] if village_lat_lon else None   # NEW: Added
    })
