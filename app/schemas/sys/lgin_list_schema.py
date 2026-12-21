from pydantic import BaseModel
from typing import List
from datetime import date


class LginListItem(BaseModel):
    pgmClssCd: str
    pgmClssNm: str
    lginUsrNm: str
    lginUsrId: str
    lginStDt: str
    lginEndDt: str
    lginMm: int


class LginListResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[LginListItem]


class LginListRequest(BaseModel):
    fmDt: date
    toDt: date
