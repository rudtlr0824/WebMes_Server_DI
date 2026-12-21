from decimal import Decimal

from pydantic import BaseModel, Field


class InaudIgsHistItem(BaseModel):
    """
    판매등록 이력 한 건
    """

    rn: int = Field(..., description="순번")
    insrlNo: str = Field(..., description="수불번호")
    insrlSeq: Decimal = Field(..., description="수불 상세 순번")
    coNm: str | None = Field(default=None, description="거래처명")
    slRlseNo: str | None = Field(default=None, description="수주번호 및 순번")
    slRlseDt: str | None = Field(default=None, description="수주일자")
    creDt: str | None = Field(default=None, description="판매등록일자")
    itmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")
    uomNm: str | None = Field(default=None, description="단위명")
    slItmQty: Decimal = Field(..., description="수주 품목 수량")
    itmQty: Decimal = Field(..., description="판매등록 수량")
    rmnQty: Decimal | None = Field(default=None, description="잔여 수량")
    slItmPrcVal: Decimal = Field(..., description="수주 품목 단가")
    itmPrc: Decimal | None = Field(default=None, description="공급가액")
    slRtnItmTaxAmt: Decimal | None = Field(default=None, description="부가세액")
    itmAmt: Decimal | None = Field(default=None, description="합계금액")
    slOrdNm: str | None = Field(default=None, description="판매등록번호 및 순번")
    slItmRmk: str | None = Field(default=None, description="수주 품목 비고")
    dueFxDt: str | None = Field(default=None, description="납기일자")
    knt: int | None = Field(default=None, description="수주일부터 판매등록일까지 경과일수")
    coNo: str | None = Field(default=None, description="거래처코드")
    slItmPrcDcRt: Decimal = Field(..., description="수주 품목 단가 할인율")
    slOrdNo: str | None = Field(default=None, description="판매등록번호")
    slOrdSeq: int | None = Field(default=None, description="판매등록순번")
    lotNo: str | None = Field(default=None, description="LOT 번호")
    slN1stNm: str | None = Field(default=None, description="판매 1차 분류명")
    slN2ndNm: str | None = Field(default=None, description="판매 2차 분류명")


class InaudIgsHistResponse(BaseModel):
    """
    판매등록 이력 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudIgsHistItem] = Field(
        default_factory=list,
        description="판매등록 완료 수불 이력 목록",
    )
