from datetime import datetime

from pydantic import BaseModel, Field


class InaudMastListItem(BaseModel):
    """
    품목입고 마스터 목록 한 건
    """

    chnlCd: str = Field(
        ...,
        description="채널코드",
    )

    yrmon: str | None = Field(
        default=None,
        description="입고 연월",
    )

    insrlNm: str | None = Field(
        default=None,
        description="수불 표시명",
    )

    insrlNo: str = Field(
        ...,
        description="수불번호",
    )

    inaudDt: str | None = Field(
        default=None,
        description="입고일자",
    )

    ordTpCd: str | None = Field(
        default=None,
        description="주문유형코드",
    )

    rqstEmpeId: str | None = Field(
        default=None,
        description="요청사원 ID",
    )

    rqstEmpeNm: str | None = Field(
        default=None,
        description="요청사원명",
    )

    ioCd: str | None = Field(
        default=None,
        description="입출고 구분코드",
    )

    creDt: str | None = Field(
        default=None,
        description="등록일시",
    )

    updDt: str | None = Field(
        default=None,
        description="상세 최종 수정일시",
    )

    areaCd: str | None = Field(
        default=None,
        description="창고코드",
    )

    areaNm: str | None = Field(
        default=None,
        description="창고명",
    )

    coCd: str | None = Field(
        default=None,
        description="거래처코드",
    )

    coNm: str | None = Field(
        default=None,
        description="거래처명",
    )

    clzFlg: str | None = Field(
        default=None,
        description="마감 여부",
    )

    inaudClzDt: datetime | None = Field(
        default=None,
        description="수불마감일시",
    )

    inaudRmk: str | None = Field(
        default=None,
        description="수불 비고",
    )

    inaudOrgNo: str | None = Field(
        default=None,
        description="원수불번호",
    )

    lotNo: str | None = Field(
        default=None,
        description="LOT 번호",
    )

    nxtMonCd: str | None = Field(
        default=None,
        description="차월코드",
    )


class InaudMastListResponse(BaseModel):
    """
    품목입고 마스터 목록 응답
    """

    rtnCd: str = Field(
        ...,
        description="처리 결과 코드",
    )

    rtnMsg: str = Field(
        ...,
        description="처리 결과 메시지",
    )

    data: list[InaudMastListItem] = Field(
        default_factory=list,
        description="품목입고 마스터 목록",
    )