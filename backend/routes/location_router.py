from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import crud, schemas
import requests
from query_generation import generate_query as generate_query_func

router = APIRouter()

@router.get("/states", response_model=list[schemas.State])
def get_states(db: Session = Depends(get_db)):
    return crud.get_states(db)

@router.get("/districts/{state_id}", response_model=list[schemas.District])
def get_districts(state_id: int, db: Session = Depends(get_db)):
    return crud.get_districts_by_state(db, state_id)

@router.get("/subdistricts/{district_id}", response_model=list[schemas.SubDistrict])
def get_subdistricts(district_id: int, db: Session = Depends(get_db)):
    return crud.get_subdistricts_by_district(db, district_id)

@router.get("/villages/{subdistrict_id}", response_model=list[schemas.Village])
def get_villages(subdistrict_id: int, db: Session = Depends(get_db)):
    return crud.get_villages_by_subdistrict(db, subdistrict_id)

@router.get("/village-latlon/{village_name}")
def get_village_latlon(village_name: str, db: Session = Depends(get_db)):
    result = crud.get_lat_lon_by_village_name(db, village_name)
    print("results :",result)
    if not result:
        raise HTTPException(status_code=404, detail="Village not found")

    # niruthi_url = f"https://gfsapiserver.apps.niruthi.com/interpolate?lat={result['latitude']}&lon={result['longitude']}"
    # niruthi_response = requests.get(niruthi_url)
    # print("api response : ",niruthi_response.json())
    # if niruthi_response.status_code != 200:
    #     raise HTTPException(status_code=500, detail="Niruthi API failed")   

    return {
        "village": village_name,
        "latitude": result["latitude"],
        "longitude": result["longitude"],
        # "niruthi_data": niruthi_response.json() if niruthi_response.status_code == 200 else {"error": "Niruthi API failed"}
    }

# @router.post("/query_generation")
# def generate_query(data: dict = Body(...), db: Session = Depends(get_db)):
#     return generate_query_func(data, db)