from decimal import Decimal

from pydantic import BaseModel, Field


class InaudDtlUpdateRequest(BaseModel):
    """
    품목입출고 상세 수정 요청

    CHNL_CD와 수정사용자 ID는 로그인 정보에서 가져온다.
    """

    insrlNo: str = Field(
        ...,
        min_length=1,
        max_length=15,
        description="수불번호",
        examples=["I260804-0001"],
    )

    insrlSeq: Decimal = Field(
        ...,
        description="수불 상세 순번",
        examples=[1],
    )

    inaudCd: str | None = Field(
        default=None,
        max_length=10,
        description="수불유형코드",
    )

    itmCd: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="품목코드",
    )

    inaudQty: Decimal = Field(
        ...,
        description="입출고 수량",
    )

    ordNo: str | None = Field(
        default=None,
        max_length=50,
        description="주문번호 또는 발주번호",
    )

    ordSeq: Decimal | None = Field(
        default=None,
        description="주문 상세 순번",
    )

    inaudRmk: str | None = Field(
        default=None,
        max_length=500,
        description="품목입출고 상세 비고",
    )

    locCd: str = Field(
        ...,
        min_length=1,
        max_length=20,
        description="재고 위치코드",
    )

    coNo: str | None = Field(
        default=None,
        max_length=50,
        description="거래처코드",
    )

    inaudPrc: Decimal | None = Field(
        default=None,
        description="입출고 단가",
    )

    inaudAmt: Decimal | None = Field(
        default=None,
        description="입출고 금액. 미입력 시 수량 × 단가로 계산",
    )

    routCd: str | None = Field(
        default=None,
        max_length=50,
        description="공정코드",
    )

    altrItmCd: str | None = Field(
        default=None,
        max_length=50,
        description="대체 품목코드",
    )

    clzFlg: str | None = Field(
        default=None,
        max_length=1,
        description="마감 여부",
    )

    slOrdNo: str | None = Field(
        default=None,
        max_length=50,
        description="판매 또는 수주번호",
    )

    slOrdSeq: int | None = Field(
        default=None,
        description="판매 또는 수주 상세 순번",
    )

    inaudRmnQty: Decimal | None = Field(
        default=None,
        description="입출고 잔량",
    )

    inaudFlg: str | None = Field(
        default=None,
        max_length=1,
        description="입출고 상태 구분값",
    )

    lotNo: str | None = Field(
        default=None,
        max_length=50,
        description="LOT 번호",
    )

    inspNo: str | None = Field(
        default=None,
        max_length=50,
        description="검사번호",
    )

    inpLotNo: str | None = Field(
        default=None,
        max_length=50,
        description="투입 LOT 번호",
    )

    prvOrdNo: str | None = Field(
        default=None,
        max_length=50,
        description="이전 주문번호",
    )

    prvOrdSeq: int | None = Field(
        default=None,
        description="이전 주문 상세 순번",
    )

    useItmQty: Decimal | None = Field(
        default=None,
        description="사용 품목수량",
    )

    lotDivNo: str | None = Field(
        default=None,
        max_length=20,
        description="LOT 분할번호",
    )

    n1stItmSzNm: str | None = Field(
        default=None,
        max_length=50,
        description="첫 번째 품목 규격명",
    )

    n2ndItmSzNm: str | None = Field(
        default=None,
        max_length=50,
        description="두 번째 품목 규격명",
    )


class InaudDtlUpdateResponse(BaseModel):
    """
    품목입출고 상세 수정 응답
    """

    rtnCd: str = Field(
        ...,
        description="처리 결과 코드",
    )

    rtnMsg: str = Field(
        ...,
        description="처리 결과 메시지",
    )

    insrlNo: str = Field(
        ...,
        description="수불번호",
    )

    insrlSeq: Decimal = Field(
        ...,
        description="수불 상세 순번",
    )

    itmCd: str = Field(
        ...,
        description="수정한 품목코드",
    )

    inaudQty: Decimal = Field(
        ...,
        description="수정한 입출고 수량",
    )

    inaudAmt: Decimal | None = Field(
        default=None,
        description="수정한 입출고 금액",
    )