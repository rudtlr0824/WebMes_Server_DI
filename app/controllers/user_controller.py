from sqlalchemy.orm import Session
from fastapi import Depends
from database import get_db
from app.services import user_service
from app.schemas.user_schema import UserCreate, UserResponse


def create_user_controller(user: UserCreate, db: Session = Depends(get_db)):
    user_service.create_user(db, user)
    return{"message": "User sucessfully create via stored procedure "}

def create_controller(user: UserCreate, db: Session = Depends(get_db)):
    user_service.create_user(db, user)
    return {"message":"User sucessfully created via stroed procedure"}


def get_users_controller(db:Session = Depends(get_db)):
    users = user_service.get_all_users(db)
    return users
