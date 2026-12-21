from pydantic import BaseModel


class YjgDanListResponse(BaseModel):
    itmOrdCd: str
    prodLvl: str
    assySeq: int
    itmCd: str
    itmNm: str
    itmSzNm: str
    inpQty: float
    totQty: float