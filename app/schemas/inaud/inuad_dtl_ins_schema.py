from decimal import Decimal

from pydantic import BaseModel, Field


class InaudDtlInsertRequest(BaseModel):
    """
    품목입출고 상세 추가 요청

    CHNL_CD와 등록사용자 ID는 로그인 정보에서 가져오고,
    INSRL_SEQ는 프로시저에서 자동 생성한다.
    """

    insrlNo: str = Field(
        ...,
        min_length=1,
        max_length=15,
        description="수불번호",
        examples=["I260803-0001"],
    )

    inaudCd: str = Field(
        ...,
        min_length=1,
        max_length=10,
        description="수불유형코드",
        examples=["PUR"],
    )

    itmCd: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="품목코드",
        examples=["ITEM001"],
    )

    inaudQty: Decimal = Field(
        ...,
        description="입출고 수량",
        examples=[10],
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
        examples=["100"],
    )

    coNo: str | None = Field(
        default=None,
        max_length=50,
        description="거래처코드",
    )

    inaudPrc: Decimal | None = Field(
        default=None,
        description="입출고 단가",
        examples=[5000],
    )

    inaudAmt: Decimal | None = Field(
        default=None,
        description=(
            "입출고 금액. 미입력하고 단가를 입력하면 "
            "프로시저에서 수량 × 단가로 자동 계산"
        ),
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


class InaudDtlInsertResponse(BaseModel):
    """
    품목입출고 상세 추가 응답
    """

    rtnCd: str = Field(
        ...,
        description="처리 결과 코드",
        examples=["OK"],
    )

    rtnMsg: str = Field(
        ...,
        description="처리 결과 메시지",
        examples=["등록 완료"],
    )

    insrlNo: str = Field(
        ...,
        description="수불번호",
    )

    insrlSeq: Decimal = Field(
        ...,
        description="생성된 수불 상세 순번",
    )

    itmCd: str = Field(
        ...,
        description="등록한 품목코드",
    )

    inaudQty: Decimal = Field(
        ...,
        description="등록한 입출고 수량",
    )

    inaudAmt: Decimal | None = Field(
        default=None,
        description="등록한 입출고 금액",
    )