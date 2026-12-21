from pydantic import BaseModel, Field
from typing import Literal


class NoticeUpdateRequest(BaseModel):
    ntcCd: Literal['A', 'C'] | None = Field(None, description='대상 게시글 구분 확인용. 생략 시 DB에서 확인하며 유형 변경은 불가', examples=['C'])
    titDesc: str       # 공지사항 제목
    subjDesc: str      # 공지사항 내용


class NoticeUpdateResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
