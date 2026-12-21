from pydantic import BaseModel, Field


class InaudIgsMstListItem(BaseModel):
    """
    판매등록 마스터 목록 한 건
    """

    rn: int = Field(..., description="순번")
    slCoCd: str | None = Field(default=None, description="거래처코드")
    coNm: str | None = Field(default=None, description="거래처명")
    slRlseNo: str = Field(..., description="수주번호")
    slRlseDt: str | None = Field(default=None, description="수주일자")
    dueFxDt: str | None = Field(default=None, description="납기일자")
    chnlCd: str = Field(..., description="채널코드")


class InaudIgsMstListResponse(BaseModel):
    """
    판매등록 마스터 목록 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudIgsMstListItem] = Field(
        default_factory=list,
        description="판매등록 가능한 수주 마스터 목록",
    )
