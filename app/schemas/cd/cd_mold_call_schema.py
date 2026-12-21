from pydantic import BaseModel
from typing import List, Optional


class CdMoldCallItem(BaseModel):
    moldNo: str
    moldSeq: int
    moldNm: Optional[str] = None
    moldSz: Optional[str] = None
    moldLocCd: Optional[str] = None
    moldLocNm: Optional[str] = None
    deltFlg: str


class CdMoldCallResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[CdMoldCallItem]