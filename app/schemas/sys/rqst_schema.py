from pydantic import BaseModel
from typing import List
from datetime import date


class RqstItem(BaseModel):
    rn: int
    ntcStsCd: str | None
    ntcStsNm: str | None
    ntcNo: int
    titDesc: str
    creDt: str   # VARCHAR(23)


class RqstListResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[RqstItem]


class RqstListRequest(BaseModel):
    fmDt: date
    toDt: date
