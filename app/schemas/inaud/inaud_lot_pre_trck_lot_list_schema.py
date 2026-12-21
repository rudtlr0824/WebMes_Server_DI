from decimal import Decimal

from pydantic import BaseModel, Field


class InaudLotPreTrckLotListItem(BaseModel):
    """
    LOT 정추적 사용 LOT 내역 한 건
    """

    itmCd: str = Field(..., description="품목코드")
    itmNm: str | None = Field(default=None, description="품명")
    itmSzNm: str | None = Field(default=None, description="규격")
    inaudDt: str | None = Field(default=None, description="수불일자 (YYYY-MM-DD)")
    inaudQty: Decimal | None = Field(default=None, description="수불수량")
    lotNo: str = Field(..., description="LOT번호")
    inDt: str | None = Field(default=None, description="LOT 입고일자")


class InaudLotPreTrckLotListResponse(BaseModel):
    """
    LOT 정추적 사용 LOT 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudLotPreTrckLotListItem] = Field(
        default_factory=list,
        description="선택한 작업지시에 실제 사용된 LOT 내역",
    )
