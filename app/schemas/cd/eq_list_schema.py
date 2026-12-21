from pydantic import BaseModel
from typing import Optional


class EqListResponse(BaseModel):
    rn: int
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
    eqLocNm: Optional[str] = None
    eqDesc: Optional[str] = None
    chnlCd: str
    inspDt: Optional[str] = None
    eqImg: Optional[str] = None
    eqSnorNo: Optional[str] = None
    eqSnorImg: Optional[str] = None
    eqTpCd: Optional[str] = None
    eqTpNm: Optional[str] = None