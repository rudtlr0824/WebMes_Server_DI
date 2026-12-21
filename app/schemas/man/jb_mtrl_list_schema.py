from pydantic import BaseModel
from typing import List


class JbMtrlItem(BaseModel):
    mtrlItmCd: str
    mtrlItmSeq: int
    itmNm: str | None = None
    itmSzNm: str | None = None
    ttlQty: float
    inaudQty: float
    rmnQty: float
    
    lotDivNo: str | None = None
    lotDivSeq: int | None = None
    ordNo: str | None = None
    ordSeq: int | None = None

class JbMtrlListResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[JbMtrlItem]


class JbMtrlListRequest(BaseModel):
    lotDivNo: str