from pydantic import BaseModel
from typing import Optional


class ItmGrpInsertRequest(BaseModel):
    itmGrpCd: str
    itmGrpNm: str
    itmGrpClssCd: str
    prntItmGrpCd: str
    deltFlg: str = "N"


class ItmGrpInsertResponse(BaseModel):
    result: int
    message: str