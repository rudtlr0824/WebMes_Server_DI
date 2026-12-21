from decimal import Decimal

from pydantic import BaseModel, Field


class QltTmpBadListItem(BaseModel):
    """
    수입검사 불량유형 한 건
    """

    chnlCd: str = Field(..., description="채널코드")
    badCd: str | None = Field(default=None, description="불량코드")
    badNm: str | None = Field(default=None, description="불량유형명")
    itmQty: Decimal | None = Field(default=None, description="불량수량")
    itmBadRmk: str | None = Field(default=None, description="불량 비고")
    gbn: str | None = Field(default=None, description="구분")


class QltTmpBadListResponse(BaseModel):
    """
    수입검사 불량유형 목록 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[QltTmpBadListItem] = Field(
        default_factory=list,
        description="수입검사 불량유형 목록",
    )
