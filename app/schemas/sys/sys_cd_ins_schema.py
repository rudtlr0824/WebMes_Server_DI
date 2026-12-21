from pydantic import BaseModel


class SysCdInsertRequest(BaseModel):
    clssTpCd: str
    clssTpNm: str
    sysFlg: str
    sysAreaCd: str | None = None
    clssCdDesc: str | None = None
    deltFlg: str = "N"   # 기본값 사용


class SysCdInsertResponse(BaseModel):
    message: str