from decimal import Decimal

from pydantic import BaseModel, Field


class InaudLotBckTrckUseListItem(BaseModel):
    """
    LOT 역추적 사용 작업지시 실적 한 건
    """

    coNm: str | None = Field(default=None, description="거래처명")
    slRlseNo: str = Field(..., description="수주번호")
    lotDivNo: str = Field(..., description="작업지시번호")
    itmCd: str = Field(..., description="생산품 품목코드")
    itmNm: str | None = Field(default=None, description="생산품 품명")
    itmSzNm: str | None = Field(default=None, description="생산품 규격")
    inaudQty: Decimal | None = Field(default=None, description="생산수량")


class InaudLotBckTrckUseListResponse(BaseModel):
    """
    LOT 역추적 사용 작업지시 실적 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudLotBckTrckUseListItem] = Field(
        default_factory=list,
        description="선택한 품목과 LOT가 사용된 작업지시 실적 목록",
    )
