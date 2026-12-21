from decimal import Decimal

from pydantic import BaseModel, Field


class QltJajuCardChartItem(BaseModel):
    """
    자주검사현황 요약 카드 + 도넛 차트 데이터
    """

    ttlCnt: int = Field(default=0, description="전체검사 건수")
    cmplCnt: int = Field(default=0, description="검사완료 건수")
    ingCnt: int = Field(default=0, description="진행중 건수")
    uninspCnt: int = Field(default=0, description="미검사 건수")
    ngCnt: int = Field(default=0, description="불합격 건수")
    okCnt: int = Field(default=0, description="정상/합격 건수")
    okRate: Decimal = Field(default=Decimal("0"), description="검사완료율(%)")


class QltJajuCardChartResponse(BaseModel):
    """
    자주검사현황 카드/도넛 차트 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: QltJajuCardChartItem = Field(
        default_factory=QltJajuCardChartItem,
        description="카드/도넛 차트 데이터",
    )
