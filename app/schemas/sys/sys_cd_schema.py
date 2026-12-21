from pydantic import BaseModel


class SysCdListResponse(BaseModel):
    clssTpCd: str
    clssTpNm: str | None = None
    sysFlg: str | None = None
    sysAreaCd: str | None = None
    clssCdDesc: str | None = None
    deltFlg: str | None = None
    chnlCd: str

    class Config:
        from_attributes = True