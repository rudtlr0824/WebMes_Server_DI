from pydantic import BaseModel
from datetime import datetime
from typing import List
from typing import Literal
from datetime import date

class NoticeItem(BaseModel):
    rn: int
    ntcNo: int        
    titDesc: str
    creDt: str        


class NoticeListResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[NoticeItem]


class NoticeListRequest(BaseModel):
    ntcCd: Literal['A', 'C'] = "A"   # 공지(A) / 게시판(C)
    fmDt: date         # 시작일
    toDt: date         # 종료일
