from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class InaudInsertItem(BaseModel):
    itmCd: str
    qty: float
    locCd: str
    ordNo: Optional[str] = None
    ordSeq: Optional[int] = None

    inaudPrc: Optional[float] = 0
    routCd: Optional[str] = None
    clzFlg: Optional[str] = "N"
    slOrdNo: Optional[str] = None
    slOrdSeq: Optional[int] = None
    inaudFlg: Optional[str] = None
    lotNo: Optional[str] = None
    inspNo: Optional[str] = None
    inpLotNo: Optional[str] = None
    prvOrdNo: Optional[str] = None
    prvOrdSeq: Optional[int] = None
    lotDivNo: Optional[str] = None
    inaudRmk: str | None = None
    
class InaudUpdateItem(BaseModel):
    insrlNo: str
    insrlSeq: int
    qty: float
    
    inaudDt: Optional[datetime] = None
    inaudRmk: Optional[str] = None


class InaudDeleteItem(BaseModel):
    insrlNo: str
    insrlSeq: int


class InaudSaveRequest(BaseModel):
    areaCd: str
    inaudDt: str
    rqstEmpeId: str
    coNo: str
    ordTpCd: str
    
    inaudOrgNo: Optional[str] = None
    lotNo: Optional[str] = None

    insertList: List[InaudInsertItem] = []
    updateList: List[InaudUpdateItem] = []
    deleteList: List[InaudDeleteItem] = []
    
    


class InaudSaveResponse(BaseModel):
    rtnCd: str
    rtnMsg: str