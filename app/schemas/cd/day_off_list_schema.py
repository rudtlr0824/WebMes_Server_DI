from pydantic import BaseModel
from typing import List, Optional


# 🔹 개별 휴무일 모델
class DayOffItem(BaseModel):
    chnl_cd: str
    expt_dt: str
    expt_rmk: Optional[str] = None
    upd_usr_id: Optional[str] = None

    class Config:
        from_attributes = True


# 🔹 응답 모델
class DayOffListResponse(BaseModel):
    items: List[DayOffItem]