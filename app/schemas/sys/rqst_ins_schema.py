from pydantic import BaseModel
from typing import Optional


class RqstInsertRequest(BaseModel):
    titDesc: str
    subjDesc: str
    fileNm: Optional[str] = None
    ntcFile: Optional[bytes] = None   # 실제 파일 bytes


class RqstInsertData(BaseModel):
    ntcNo: int


class RqstInsertResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: RqstInsertData
