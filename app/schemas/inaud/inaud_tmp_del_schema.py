from decimal import Decimal

from pydantic import BaseModel, Field


class InaudTmpDeleteResponse(BaseModel):
    """
    발주 가입고 내역 삭제 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    inaudTmpNo: str = Field(..., description="삭제한 가입고번호")
    inaudTmpSeq: Decimal = Field(..., description="삭제한 가입고순번")
