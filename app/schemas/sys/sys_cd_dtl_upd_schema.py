from pydantic import BaseModel
from typing import Optional


class SysCdDtlUpdateRequest(BaseModel):
    clssTpCd: str
    clssCd: str
    clssDesc: Optional[str] = None
    useEndDt: Optional[str] = None
    clssOrdSeq: int
    deltFlg: str


class SysCdDtlUpdateResponse(BaseModel):
    message: str