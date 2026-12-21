from pydantic import BaseModel
from typing import Optional


class RoutInsertRequest(BaseModel):
    routOrdSeq: int
    routCd: str
    routNm: str
    locCd: Optional[str] = None
    routRmk: Optional[str] = None


class RoutInsertResponse(BaseModel):
    result: int
    message: str