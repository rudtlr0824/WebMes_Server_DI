from pydantic import BaseModel, Field


class CdItmImgInsResponse(BaseModel):
    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
