from pydantic import BaseModel


class NtcFileResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
