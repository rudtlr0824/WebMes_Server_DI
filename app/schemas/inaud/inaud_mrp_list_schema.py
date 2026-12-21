from decimal import Decimal

from pydantic import BaseModel, Field


class InaudMrpListItem(BaseModel):
    """
    작업지시별 BOM 소요량 한 건
    """

    itmCd: str = Field(..., description="BOM 자품목 코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")

    reqQty: Decimal = Field(..., description="BOM 기준 필요수량")
    outQty: Decimal = Field(..., description="현재까지 생산불출된 수량")
    rmnQty: Decimal = Field(..., description="잔여 필요수량")

    n1stItmGrpNm: str | None = Field(default=None, description="품목 1차 그룹명")
    mtrlNmNm: str | None = Field(default=None, description="차종 또는 재질 관련 명칭")
    itmQty: Decimal = Field(..., description="현재 재고수량")


class InaudMrpListResponse(BaseModel):
    """
    작업지시별 BOM 소요량 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudMrpListItem] = Field(
        default_factory=list,
        description="작업지시별 BOM 소요량 목록",
    )
