from pydantic import BaseModel


class SysUsrPgmResponse(BaseModel):
    mdlId: str
    prntMdlId: str | None = None
    mdlNm: str
    visFlg: int
    updFlg: int
    pgmCd: str | None = None
    chnlCd: str
    image: str | None = None

    class Config:
        from_attributes = True