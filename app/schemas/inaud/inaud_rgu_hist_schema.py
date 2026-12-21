from decimal import Decimal

from pydantic import BaseModel, Field


class InaudRguHistItem(BaseModel):
    """
    발주 정입고 등록내역 한 건
    """

    rn: int = Field(..., description="순번")
    creDt: str | None = Field(default=None, description="정입고 등록일자")
    insrlNm: str | None = Field(default=None, description="입고번호 및 순번")
    coNm: str | None = Field(default=None, description="거래처명")
    itmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")
    purQty: Decimal | None = Field(default=None, description="발주수량")
    itmQty: Decimal | None = Field(default=None, description="가입고수량")
    inaudQty: Decimal | None = Field(default=None, description="정입고수량")
    purRmnQty: Decimal | None = Field(default=None, description="정입고 잔량")
    uomNm: str | None = Field(default=None, description="단위명")
    inaudPrc: Decimal | None = Field(default=None, description="정입고 단가")
    inaudAmt: Decimal | None = Field(default=None, description="정입고 금액")
    purOrdNm: str | None = Field(default=None, description="발주번호 및 순번")
    inaudRmk: str | None = Field(default=None, description="정입고 비고")
    itmGrpClssCd: str | None = Field(default=None, description="품목 그룹 분류코드")
    n1stItmGrpCd: str | None = Field(default=None, description="품목 대그룹코드")
    n1stItmGrpNm: str | None = Field(default=None, description="품목 대그룹명")
    mtrlNmNm: str | None = Field(default=None, description="품목군명")
    ordNo: str | None = Field(default=None, description="발주번호")
    ordSeq: Decimal | None = Field(default=None, description="발주 상세 순번")
    insrlNo: str = Field(..., description="입고번호")
    insrlSeq: Decimal = Field(..., description="입고 상세 순번")
    coNo: str | None = Field(default=None, description="거래처코드")


class InaudRguHistResponse(BaseModel):
    """
    발주 정입고 등록내역 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudRguHistItem] = Field(
        default_factory=list,
        description="발주 정입고 완료 등록내역",
    )
