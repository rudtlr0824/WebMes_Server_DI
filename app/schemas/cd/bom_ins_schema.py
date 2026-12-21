from pydantic import BaseModel
from typing import Optional


class BomInsertRequest(BaseModel):
    cmpoCd: str
    assyCd: str
    routCd: str
    inpQty: Optional[float] = None
    torVal: Optional[float] = None
    bomDesc: Optional[str] = None
    locRmk: Optional[str] = None
    useStDt: Optional[str] = None
    useEndDt: Optional[str] = None


class BomInsertResponse(BaseModel):
    result: int
    message: str