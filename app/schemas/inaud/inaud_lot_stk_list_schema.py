from decimal import Decimal

from pydantic import BaseModel, Field


class InaudLotStkListItem(BaseModel):
    """
    LOT별 재고 내역 한 건
    """

    lotNo: str = Field(..., description="LOT번호")
    inQty: Decimal | None = Field(default=None, description="LOT 입고수량")
    outQty: Decimal | None = Field(default=None, description="LOT 출고수량")
    stkQty: Decimal | None = Field(default=None, description="LOT 현재재고수량")
    inDt: str | None = Field(default=None, description="LOT 입고일자")
    coNo: str | None = Field(default=None, description="거래처")
    makeLotNo: str | None = Field(default=None, description="원청 LOT번호")
    coMakeNo: str | None = Field(default=None, description="업체품번")
    remark: str | None = Field(default=None, description="비고")
    scdLot: str | None = Field(default=None, description="SCD LOT")
    itmCd: str = Field(..., description="품번")


class InaudLotStkListResponse(BaseModel):
    """
    LOT재고 상세 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudLotStkListItem] = Field(
        default_factory=list,
        description="선택한 품목의 LOT별 재고 내역",
    )
