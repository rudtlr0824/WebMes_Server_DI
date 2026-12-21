from decimal import Decimal

from pydantic import BaseModel, Field


class TrdStmtItem(BaseModel):
    """거래명세서 발행 대상 판매출고 상세 한 건"""

    rn: int = Field(..., description="순번")
    insrlNo: str = Field(..., description="출고번호")
    insrlSeq: Decimal = Field(..., description="출고순번")
    slRlseNo: str | None = Field(default=None, description="수주번호")
    slRlseDt: str | None = Field(default=None, description="수주일자 (YYYY-MM-DD)")
    inaudDt: str | None = Field(default=None, description="출고일자 (YYYY-MM-DD)")
    coNo: str | None = Field(default=None, description="거래처코드")
    coNm: str | None = Field(default=None, description="거래처명")
    itmCd: str | None = Field(default=None, description="품번")
    itmNm: str | None = Field(default=None, description="품명")
    slItmQty: Decimal | None = Field(default=None, description="수주수량")
    inaudQty: Decimal | None = Field(default=None, description="출고수량")
    itmPrc: Decimal | None = Field(default=None, description="단가")
    supplyAmt: Decimal | None = Field(default=None, description="공급가")
    taxAmt: Decimal | None = Field(default=None, description="부가세")
    totalAmt: Decimal | None = Field(default=None, description="합계금액")
    inaudRmk: str | None = Field(default=None, description="비고")


class TrdStmtResponse(BaseModel):
    """거래명세서 목록 조회 응답"""

    items: list[TrdStmtItem] = Field(default_factory=list, description="판매출고 상세 목록")
