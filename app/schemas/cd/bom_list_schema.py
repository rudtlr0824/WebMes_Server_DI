from pydantic import BaseModel
from typing import Optional


class BomListResponse(BaseModel):
    rn: int
    lvl: int
    itmDesc: str
    cmpoCd1: str
    assyCd1: Optional[str] = None
    cmpoCd: str
    assyCd: str
    locRmk: Optional[str] = None