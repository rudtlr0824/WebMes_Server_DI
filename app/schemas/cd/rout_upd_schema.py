from pydantic import BaseModel
from typing import Optional


class RoutUpdateRequest(BaseModel):
    routOrdSeq: int
    routCd: str
    routNm: str
    locCd: Optional[str] = None
    routRmk: Optional[str] = None
    deltFlg: str = "N"


class RoutUpdateResponse(BaseModel):
    result: int
    message: str