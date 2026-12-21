from pydantic import BaseModel


class NoticeDeleteResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
