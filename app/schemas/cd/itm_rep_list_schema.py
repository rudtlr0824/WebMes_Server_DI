from pydantic import BaseModel
from typing import Optional

class ItmRepListResponse(BaseModel):
    chnlCd: str
    carTpCd: str
    carTpNm: str
    carTpSubNm: str
    coCd: Optional[str] = None
    coNm: Optional[str] = None
    deltFlg: str