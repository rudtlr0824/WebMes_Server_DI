from pydantic import BaseModel
from typing import Optional


class NoticeDetailItem(BaseModel):
    creUsrNm: str          # 작성자 이름
    creDt: str             # 작성일 (YYYY-MM-DD)
    updDt: Optional[str]   # 수정일 (없을 수 있음)
    subjDesc: str          # 공지사항 내용
    hasFile: bool = False
    fileNm: Optional[str] = None
    downloadUrl: Optional[str] = None


class NoticeDetailResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: Optional[NoticeDetailItem]
