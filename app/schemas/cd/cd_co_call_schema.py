from pydantic import BaseModel
from typing import List


class CdCoCallItem(BaseModel):
    coNo: str
    coNm: str


class CdCoCallResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[CdCoCallItem]


class CdCoCallRequest(BaseModel):
    coTpCd: str | None = None