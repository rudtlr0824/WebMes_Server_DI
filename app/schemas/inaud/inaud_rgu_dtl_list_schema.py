from decimal import Decimal

from pydantic import BaseModel, Field


class InaudRguDtlListItem(BaseModel):
    """
    발주 정입고 품목 상세 한 건
    """

    rn: int = Field(..., description="순번")
    purDt: str | None = Field(default=None, description="발주일자")
    purOrdNm: str | None = Field(default=None, description="발주번호 및 순번")
    itmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")
    itmQty: Decimal | None = Field(default=None, description="가입고수량")
    purRmnQty: Decimal | None = Field(default=None, description="정입고 가능 잔량")
    purInQty: Decimal | None = Field(default=None, description="정입고 수량")
    uomNm: str | None = Field(default=None, description="단위명")
    coUtPrc: Decimal | None = Field(default=None, description="거래처 단가")
    purAmt: Decimal | None = Field(default=None, description="정입고 금액")
    inaudTmpNm: str | None = Field(default=None, description="가입고번호 및 순번")
    itmRmk: str | None = Field(default=None, description="정입고 비고")
    n1stItmGrpNm: str | None = Field(default=None, description="품목 대그룹명")
    mtrlNmNm: str | None = Field(default=None, description="품목군명")
    inaudTmpNo: str = Field(..., description="가입고번호")
    inaudTmpSeq: Decimal = Field(..., description="가입고 상세 순번")
    purOrdNo: str | None = Field(default=None, description="발주번호")
    purOrdSeq: Decimal | None = Field(default=None, description="발주 상세 순번")


class InaudRguDtlListResponse(BaseModel):
    """
    발주 정입고 품목 상세 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudRguDtlListItem] = Field(
        default_factory=list,
        description="정입고 가능한 가입고 품목 상세 목록",
    )
