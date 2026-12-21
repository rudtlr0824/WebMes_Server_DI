# app/dependencies.py
from typing import Generator
from sqlalchemy.orm import Session, sessionmaker
from fastapi import HTTPException

# ... (DB 세팅 생략)

class CurrentUser:
    def __init__(self, id: int):
        self.id = id

def get_current_user() -> CurrentUser:
    # 실제 구현에서는 JWT에서 사용자 ID 추출
    user_id = 32  # 예시
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return CurrentUser(id=user_id)
