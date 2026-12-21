from pydantic import BaseModel, Field


class InaudLotBckTrckItem(BaseModel):
    """
    LOT 역추적 품목 한 건
    """

    itmCd: str = Field(..., description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="규격")


class InaudLotBckTrckResponse(BaseModel):
    """
    LOT 역추적 품목 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudLotBckTrckItem] = Field(
        default_factory=list,
        description="LOT 재고 이력이 존재하는 품목 목록",
    )
