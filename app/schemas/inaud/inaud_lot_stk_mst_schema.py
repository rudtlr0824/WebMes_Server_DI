from decimal import Decimal

from pydantic import BaseModel, Field


class InaudLotStkMstItem(BaseModel):
    """
    품목별 LOT 재고 한 건
    """

    itmCd: str = Field(..., description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="규격")
    stkQty: Decimal | None = Field(default=None, description="LOT 현재재고수량")


class InaudLotStkMstResponse(BaseModel):
    """
    품목별 LOT 재고 마스터 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudLotStkMstItem] = Field(
        default_factory=list,
        description="품목별 LOT 현재재고 목록",
    )
