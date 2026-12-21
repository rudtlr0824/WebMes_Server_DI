from pydantic import BaseModel


class ItmGrpUpdateRequest(BaseModel):
    itmGrpCd: str
    itmGrpNm: str
    itmGrpClssCd: str
    prntItmGrpCd: str
    deltFlg: str


class ItmGrpUpdateResponse(BaseModel):
    result: int
    message: str