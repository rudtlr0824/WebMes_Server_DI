from pydantic import BaseModel, Field


class InaudLotPreTrckItem(BaseModel):
    """
    LOT 정추적 수주정보 한 건
    """

    slRlseNo: str = Field(..., description="수주번호")
    coNm: str | None = Field(default=None, description="거래처명")


class InaudLotPreTrckResponse(BaseModel):
    """
    LOT 정추적 수주정보 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudLotPreTrckItem] = Field(
        default_factory=list,
        description="작업지시 기준일자 이후의 수주정보 목록",
    )
