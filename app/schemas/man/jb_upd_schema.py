from pydantic import BaseModel
from typing import Optional


class JbUpdateRequest(BaseModel):
    prodOrdNo: str
    procLotNo: str
    prodOrdSeq: int

    makeDt: Optional[str] = None
    makeEndDt: Optional[str] = None
    makeUsrId: Optional[str] = None
    itmQty: Optional[float] = None
    eqNo: Optional[str] = None
    moldNo: Optional[str] = None
    clzFlg: Optional[str] = None

    n2ndRoutRmk: Optional[str] = None   
    locCd: Optional[str] = None         


class JbUpdateResponse(BaseModel):
    rtnCd: Optional[str] = "OK"
    rtnMsg: Optional[str] = ""