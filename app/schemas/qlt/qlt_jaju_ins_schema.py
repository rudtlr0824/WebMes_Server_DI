from pydantic import BaseModel, Field
from datetime import date


class QltJajuInsRequest(BaseModel):
    itmCd: str = Field(..., max_length=25)
    gbn: str = Field(..., max_length=20)  # A: 초물, B: 중물, C: 종물, Z: 완료, ALL: 초/중/종 일괄등록
    inspDt: date
    custItmCd: str = Field(..., max_length=50)


class QltJajuInsResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    rowCount: int = 0