# backend/routes/advice_routes.py

# from fastapi import APIRouter, Request
# from controllers.advice_controller import get_advice

# router = APIRouter()

# @router.post("/")
# async def advice_route(request: Request):
#     data = await request.json()
#     return get_advice(data)


from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session
from controllers.advice_controller import get_advice
from database import get_db

router = APIRouter()

@router.post("/get_advice")
async def advice_route(request: Request, db: Session = Depends(get_db)):
    data = await request.json()
    return get_advice(data, db)
