from pydantic import BaseModel, Field
from typing import Literal
from typing import Optional


class NoticeInsertRequest(BaseModel):
    ntcCd: Literal['A', 'C'] = Field('A', description='게시글 구분: A 공지사항 / C 게시판', examples=['C'])
    titDesc: str                  # 제목
    subjDesc: str                 # 내용
    file_Nm: Optional[str] = None # 파일명
    ntc_File: Optional[str] = None  # 파일 내용(Base64 or 문자열 처리)


class NoticeInsertData(BaseModel):
    ntcNo: int


class NoticeInsertResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: NoticeInsertData
