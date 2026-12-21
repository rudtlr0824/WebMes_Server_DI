from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class EqMoldItem(BaseModel):
    nm: str
    sortNo: int
    creDt: Optional[datetime] = None
    moldCd: Optional[str] = None
    moldSeq: Optional[int] = None
    moldNm: Optional[str] = None


class EqMoldListResponse(BaseModel):
    result: int
    message: str
    data: List[EqMoldItem]