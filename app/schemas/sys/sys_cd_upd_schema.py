from pydantic import BaseModel
from typing import Optional


class SysCdUpdateRequest(BaseModel):
    clssTpCd: str
    clssTpNm: str
    sysFlg: str
    sysAreaCd: Optional[str] = None
    clssCdDesc: Optional[str] = None
    deltFlg: str


class SysCdUpdateResponse(BaseModel):
    message: str