from pydantic import BaseModel


class SysCdDtlResponse(BaseModel):
    clssTpCd: str
    clssCd: str
    clssDesc: str | None = None
    useStDt: str | None = None
    useEndDt: str | None = None
    clssOrdSeq: int | None = None
    deltFlg: str | None = None
    chnlCd: str

    class Config:
        from_attributes = True