from decimal import Decimal

from pydantic import BaseModel, Field


class InaudIgsDeleteResponse(BaseModel):
    """
    판매등록 내역 삭제 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    slOrdNo: str = Field(..., description="삭제한 판매등록번호")
    slOrdSeq: Decimal = Field(..., description="삭제한 판매등록순번")
    insrlNo: str = Field(..., description="삭제한 연결 수불번호")
    insrlSeq: Decimal = Field(..., description="삭제한 연결 수불순번")
