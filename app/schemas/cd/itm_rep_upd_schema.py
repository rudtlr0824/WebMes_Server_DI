from pydantic import BaseModel


class ItmRepUpdateRequest(BaseModel):
    carTpCd: str
    carTpNm: str
    carTpSubNm: str
    coCd: str | None = None
    deltFlg: str


class ItmRepUpdateResponse(BaseModel):
    result: int
    message: str