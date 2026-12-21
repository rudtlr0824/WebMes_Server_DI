from pydantic import BaseModel
from typing import List, Optional


class CdEqCallItem(BaseModel):
    prodEqNo: str
    eqNm: Optional[str] = None
    eqSzNm: Optional[str] = None
    eqLocCd: Optional[str] = None
    eqLocNm: Optional[str] = None
    deltFlg: str


class CdEqCallResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[CdEqCallItem]