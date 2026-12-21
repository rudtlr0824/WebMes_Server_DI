from decimal import Decimal

from pydantic import BaseModel, Field


class InaudIgfDeleteResponse(BaseModel):
    """
    생산불출 삭제 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    insrlNo: str = Field(..., description="삭제한 생산불출번호")
    insrlSeq: Decimal = Field(..., description="삭제한 생산불출 상세 순번")
