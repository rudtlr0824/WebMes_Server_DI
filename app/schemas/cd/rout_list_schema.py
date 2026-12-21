from pydantic import BaseModel
from typing import Optional


class RoutListResponse(BaseModel):
    rn: int
    routOrdSeq: int
    routCd: Optional[str] = None
    routNm: Optional[str] = None
    chnlCd: str
    locCd: Optional[str] = None
    routRmk: Optional[str] = None