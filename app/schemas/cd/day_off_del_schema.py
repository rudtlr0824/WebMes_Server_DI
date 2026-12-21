from pydantic import BaseModel


# 🔹 요청 모델
class DayOffDeleteRequest(BaseModel):
    expt_dt: str   # yyyy-mm-dd


# 🔹 응답 모델
class DayOffDeleteResponse(BaseModel):
    message: str