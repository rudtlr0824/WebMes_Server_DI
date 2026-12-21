from pydantic import BaseModel

# 회원가입시 데이터 검증
class UserCreate(BaseModel):
    name: str
    phone: str
    
class UserRequest(BaseModel):
    name: str
    phone: str
    
class UserResponse(BaseModel):
    id: int
    name: str
    phone:str 
    
class Config:
    from_attributes = True