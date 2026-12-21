from decimal import Decimal

from pydantic import BaseModel, Field


class QltTmpBadDeleteResponse(BaseModel):
    """
    수입검사 불량유형 삭제 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    inspNo: str = Field(..., description="삭제한 검사번호")
    inspSeq: Decimal = Field(..., description="삭제한 검사순번")
    badCd: str = Field(..., description="삭제한 불량코드")
    gbn: str = Field(..., description="삭제한 구분")
