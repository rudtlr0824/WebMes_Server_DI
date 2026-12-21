from pydantic import BaseModel


class YjgDaListResponse(BaseModel):
    itmOrdCd: str
    prodLvl: str
    assySeq: int
    itmCd: str
    itmNm: str
    itmSzNm: str
    inpQty: float
    totQty: float