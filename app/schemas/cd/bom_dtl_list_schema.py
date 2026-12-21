from pydantic import BaseModel
from typing import Optional


class BomDtlListResponse(BaseModel):
    chk: str
    rn: int
    cmpoCd: str
    itmNm: Optional[str] = None
    itmSzNm: Optional[str] = None
    uomCd: Optional[str] = None
    uomNm: Optional[str] = None
    inpQty: Optional[float] = None
    torVal: Optional[float] = None
    routCd: Optional[str] = None
    bomDesc: Optional[str] = None
    assySeq: Optional[int] = None
    routNm: Optional[str] = None
    locRmk: Optional[str] = None
    useStDt: Optional[str] = None
    useEndDt: Optional[str] = None
    itmInclFlg: Optional[str] = None