from pydantic import BaseModel
from typing import Optional

class JjgDanListResponse(BaseModel):
    itmOrdCd: str
    prodLvl: str
    assySeq: int
    itmCd: str
    itmNm: str
    itmSzNm: Optional[str] = None
    inpQty: float
    totQty: float