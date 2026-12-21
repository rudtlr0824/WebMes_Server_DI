from decimal import Decimal

from pydantic import BaseModel, Field


class InaudStkLocListItem(BaseModel):
    """
    품목별 창고 재고 한 건
    """

    locCd: str = Field(..., description="창고코드")
    locNm: str | None = Field(default=None, description="창고명")
    itmQty: Decimal | None = Field(default=None, description="현재고수량")


class InaudStkLocListResponse(BaseModel):
    """
    품목별 창고 재고 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudStkLocListItem] = Field(
        default_factory=list,
        description="선택 품목의 창고별 현재고 목록",
    )
