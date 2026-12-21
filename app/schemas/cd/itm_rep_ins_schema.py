from pydantic import BaseModel


class ItmRepInsertRequest(BaseModel):
    carTpCd: str
    carTpNm: str
    carTpSubNm: str
    coCd: str
    deltFlg: str = "N"


class ItmRepInsertResponse(BaseModel):
    result: int
    message: str