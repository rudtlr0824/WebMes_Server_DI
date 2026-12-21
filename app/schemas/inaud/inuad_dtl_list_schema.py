from decimal import Decimal

from pydantic import BaseModel, Field


class InaudDtlListItem(BaseModel):
    """
    품목입출고 상세 목록 한 건
    """

    chnlCd: str = Field(
        ...,
        description="채널코드",
    )

    rn: int = Field(
        ...,
        description="화면 표시용 순번",
    )

    insrlNo: str = Field(
        ...,
        description="수불번호",
    )

    insrlSeq: Decimal = Field(
        ...,
        description="수불 상세 순번",
    )

    inaudCd: str | None = Field(
        default=None,
        description="수불유형코드",
    )

    inaudNm: str | None = Field(
        default=None,
        description="수불유형명",
    )

    locCd: str = Field(
        ...,
        description="창고코드",
    )

    locNm: str | None = Field(
        default=None,
        description="창고위치명",
    )

    inaudDt: str | None = Field(
        default=None,
        description="상세 수불일자",
    )

    coNo: str | None = Field(
        default=None,
        description="거래처코드",
    )

    coNm: str | None = Field(
        default=None,
        description="거래처명",
    )

    n1stItmGrpNm: str | None = Field(
        default=None,
        description="품목 대그룹명",
    )

    mtrlNmNm: str | None = Field(
        default=None,
        description="자재명 또는 차종명",
    )

    itmCd: str | None = Field(
        default=None,
        description="품목코드",
    )

    itmNm: str | None = Field(
        default=None,
        description="품목명",
    )

    itmSzNm: str | None = Field(
        default=None,
        description="품목 규격명",
    )

    uomCd: str | None = Field(
        default=None,
        description="단위코드",
    )

    uomNm: str | None = Field(
        default=None,
        description="단위명",
    )

    inaudQty: Decimal | None = Field(
        default=None,
        description="입출고 수량",
    )

    inaudPrc: Decimal | None = Field(
        default=None,
        description="입출고 단가",
    )

    inaudAmt: Decimal | None = Field(
        default=None,
        description="입출고 금액",
    )

    itmWgt: Decimal | None = Field(
        default=None,
        description="품목 중량",
    )

    ordNo: str | None = Field(
        default=None,
        description="주문번호 또는 발주번호",
    )

    ordSeq: Decimal | None = Field(
        default=None,
        description="주문 상세 순번",
    )

    clzFlg: str | None = Field(
        default=None,
        description="품목 마감 여부",
    )

    itmLocNm: str | None = Field(
        default=None,
        description="품목 창고 위치명",
    )

    mdQty: Decimal | None = Field(
        default=None,
        description="관리단위 환산 수량",
    )

    lotNo: str | None = Field(
        default=None,
        description="LOT 번호",
    )

    inaudRmk: str | None = Field(
        default=None,
        description="입출고 상세 비고",
    )


class InaudDtlListResponse(BaseModel):
    """
    품목입출고 상세 목록 조회 응답
    """

    rtnCd: str = Field(
        ...,
        description="처리 결과 코드",
    )

    rtnMsg: str = Field(
        ...,
        description="처리 결과 메시지",
    )

    data: list[InaudDtlListItem] = Field(
        default_factory=list,
        description="품목입출고 상세 목록",
    )