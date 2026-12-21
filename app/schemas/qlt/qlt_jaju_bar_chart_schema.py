from pydantic import BaseModel, Field


class QltJajuBarChartItem(BaseModel):
    """
    자주검사현황 월별 막대 차트 한 건
    """

    inspYm: str = Field(..., description="검사년월 (YYYY-MM)")
    ttlCnt: int = Field(default=0, description="전체검사 건수")
    okCnt: int = Field(default=0, description="정상/합격 건수")
    ngCnt: int = Field(default=0, description="불합격 건수")
    ingCnt: int = Field(default=0, description="진행중 건수")
    uninspCnt: int = Field(default=0, description="미검사 건수")


class QltJajuBarChartResponse(BaseModel):
    """
    자주검사현황 막대 차트 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[QltJajuBarChartItem] = Field(
        default_factory=list,
        description="월별 막대 차트 데이터",
    )
