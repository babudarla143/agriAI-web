from sqlalchemy.orm import Session
from models import State, District, SubDistrict, Village
from sqlalchemy import func  

def get_states(db: Session):
    return db.query(State).all()

def get_districts_by_state(db: Session, state_id: int):
    return db.query(District).filter(District.state_id == state_id).all()

def get_subdistricts_by_district(db: Session, district_id: int):
    return db.query(SubDistrict).filter(SubDistrict.district_id == district_id).all()

def get_villages_by_subdistrict(db: Session, sub_district_id: int):
    return db.query(Village).filter(Village.sub_district_id == sub_district_id).all()

def get_lat_lon_by_village_name(db: Session, village_name: str):
    village = (
        db.query(Village)
        .filter(func.lower(func.trim(Village.name)) == village_name.strip().lower())
        .first()
    )
    if village:
        return {
            "latitude": village.latitude,
            "longitude": village.longitude
        }
    return None

def get_village_name_by_code(db: Session, village_code: int):
    village = db.query(Village).filter(Village.id == village_code).first()
    return village.name if village else None







