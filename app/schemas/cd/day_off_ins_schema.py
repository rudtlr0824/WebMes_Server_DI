from pydantic import BaseModel
from typing import Optional


# 🔹 요청 모델
class DayOffInsertRequest(BaseModel):
    expt_dt: str          # yyyy-mm-dd
    expt_rmk: Optional[str] = None


# 🔹 응답 모델
class DayOffInsertResponse(BaseModel):
    message: str