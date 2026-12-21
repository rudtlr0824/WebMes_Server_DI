from pydantic import BaseModel
from typing import List
from datetime import datetime


class JbMtrlHisItem(BaseModel):
    ordNo: str
    ordSeq: int
    insrlNo: str
    insrlSeq: int

    itmCd: str
    itmNm: str | None = None
    itmSzNm: str | None = None

    inaudQty: float
    creDt: datetime
    inaudRmk: str | None = None


class JbMtrlHisResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[JbMtrlHisItem]