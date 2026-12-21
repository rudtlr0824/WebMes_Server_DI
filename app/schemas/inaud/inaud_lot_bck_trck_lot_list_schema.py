from decimal import Decimal

from pydantic import BaseModel, Field


class InaudLotBckTrckLotListItem(BaseModel):
    """
    LOT 역추적 보유 LOT 한 건
    """

    lotNo: str = Field(..., description="LOT번호")
    inQty: Decimal | None = Field(default=None, description="LOT 입고수량")
    outQty: Decimal | None = Field(default=None, description="LOT 출고수량")
    stkQty: Decimal | None = Field(default=None, description="LOT 현재재고수량")
    inDt: str | None = Field(default=None, description="LOT 입고일자 (YYYY-MM-DD)")


class InaudLotBckTrckLotListResponse(BaseModel):
    """
    LOT 역추적 보유 LOT 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudLotBckTrckLotListItem] = Field(
        default_factory=list,
        description="선택한 품목의 보유 LOT 목록",
    )
