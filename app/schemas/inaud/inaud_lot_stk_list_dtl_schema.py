from decimal import Decimal

from pydantic import BaseModel, Field


class InaudLotStkListDtlItem(BaseModel):
    """
    LOT재고 수불내역 한 건
    """

    inaudDt: str | None = Field(default=None, description="수불일자")
    inQty: Decimal | None = Field(default=None, description="입고수량")
    outQty: Decimal | None = Field(default=None, description="출고수량")
    stkQty: int = Field(..., description="재고수량")
    coNm: str | None = Field(default=None, description="거래처명")


class InaudLotStkListDtlResponse(BaseModel):
    """
    LOT재고 수불내역 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudLotStkListDtlItem] = Field(
        default_factory=list,
        description="선택한 품목과 LOT의 수불내역",
    )
