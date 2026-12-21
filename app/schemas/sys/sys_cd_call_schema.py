from pydantic import BaseModel
from typing import List
from typing import Optional

class SysCdCallItem(BaseModel):
    clssCd: str
    clssDesc: Optional[str] = None


class SysCdCallResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[SysCdCallItem]