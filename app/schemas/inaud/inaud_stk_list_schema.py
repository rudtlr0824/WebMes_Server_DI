from decimal import Decimal

from pydantic import BaseModel, Field


class InaudStkListItem(BaseModel):
    """
    현재고현황 품목 한 건
    """

    rn: int = Field(..., description="순번")
    itmCd: str = Field(..., description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="규격")
    itmQty: Decimal | None = Field(default=None, description="현재고수량")


class InaudStkListResponse(BaseModel):
    """
    현재고현황 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudStkListItem] = Field(
        default_factory=list,
        description="품목별 현재고 목록",
    )
