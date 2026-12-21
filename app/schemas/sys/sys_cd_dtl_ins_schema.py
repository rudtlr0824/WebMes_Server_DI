from pydantic import BaseModel
from typing import Optional


class SysCdDtlInsertRequest(BaseModel):
    clssTpCd: str
    clssCd: str
    clssDesc: Optional[str] = None
    useEndDt: Optional[str] = None  # yyyy-mm-dd
    clssOrdSeq: int
    deltFlg: str = "N"


class SysCdDtlInsertResponse(BaseModel):
    message: str