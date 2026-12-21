from fastapi import APIRouter
from fastapi import Depends
from database import get_db
from app.controllers import user_controller
from app.schemas.user_schema import UserCreate, UserResponse
from typing import List
from sqlalchemy.orm import Session

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=dict)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    return user_controller.create_user_controller(user, db)

#test git hub
@router.get("/", response_model=List[UserResponse])
def get_users():
    return user_controller.get_users_controller()