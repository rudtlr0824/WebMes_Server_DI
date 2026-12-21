from pydantic import BaseModel, Field


class InaudTmpMstListItem(BaseModel):
    """
    발주 가입고 거래처 목록 한 건
    """

    coNo: str = Field(..., description="거래처코드")
    coNm: str | None = Field(default=None, description="거래처명")
    chnlCd: str = Field(..., description="채널코드")


class InaudTmpMstListResponse(BaseModel):
    """
    발주 가입고 거래처 목록 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudTmpMstListItem] = Field(
        default_factory=list,
        description="추가 가입고가 가능한 발주 거래처 목록",
    )
