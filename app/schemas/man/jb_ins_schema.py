from typing import Optional

from pydantic import BaseModel


class JbInsertRequest(BaseModel):
    prodOrdNo: str
    routItmCd: str

    makeDt: Optional[str] = None
    makeEndDt: Optional[str] = None
    makeUsrId: Optional[str] = None
    itmQty: Optional[float] = None

    eqNo: Optional[str] = None
    moldNo: Optional[str] = None
    clzFlg: Optional[str] = None
    n2ndRoutRmk: Optional[str] = None
    locCd: Optional[str] = None


class JbInsertData(BaseModel):
    procLotNo: Optional[str] = None


class JbInsertResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: Optional[JbInsertData] = None
