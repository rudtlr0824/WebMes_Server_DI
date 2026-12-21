from pydantic import BaseModel
from typing import Optional


class EqUpdateRequest(BaseModel):
    prodEqNo: str
    eqMdlNm: Optional[str] = None
    eqNm: Optional[str] = None
    eqSzNm: Optional[str] = None
    mnMtrCsmCtnt: Optional[str] = None
    eqQty: Optional[int] = None
    eqMkrNm: Optional[str] = None
    eqPurAmt: Optional[float] = None
    eqPurYrmon: Optional[str] = None
    eqGrdCd: Optional[str] = None
    ballStarAreaCtnt: Optional[str] = None
    usgDesc: Optional[str] = None
    eqLocCd: Optional[str] = None
    eqDesc: Optional[str] = None
    inspDt: Optional[str] = None
    eqImg: Optional[str] = None
 
    eqTpCd: Optional[str] = None


class EqUpdateResponse(BaseModel):
    result: int
    message: str