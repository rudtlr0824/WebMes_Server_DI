from pydantic import BaseModel
from typing import Optional

class JjgDaListResponse(BaseModel):
    itmOrdCd: str
    prodLvl: str
    assySeq: Optional[int] = None
    itmCd: str
    itmNm: str
    itmSzNm: Optional[str] = None
    inpQty: float
    totQty: float