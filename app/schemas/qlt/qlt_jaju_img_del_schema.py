from pydantic import BaseModel, Field


class QltJajuImgDelRequest(BaseModel):
    itmCd: str = Field(..., max_length=25)


class QltJajuImgDelResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    rowCount: int = 0