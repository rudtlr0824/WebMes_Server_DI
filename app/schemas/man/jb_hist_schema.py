from decimal import Decimal

from pydantic import BaseModel, Field


class JbHistItem(BaseModel):
    ordDt: str = Field(..., description="지시일자")
    jbOrdNo: str = Field(..., description="작업지시번호")
    jbStatus: str = Field(..., description="작업지시 현황")
    itmCd: str = Field(..., description="품번")
    itmNm: str = Field(..., description="품명")
    itmSzNm: str = Field(..., description="규격")
    uomNm: str = Field(..., description="단위")
    ordNo: str = Field(..., description="주문번호")
    ordQty: Decimal = Field(..., description="지시수량")
    prodQty: Decimal = Field(..., description="실적수량")
    coNm: str = Field(..., description="수주 거래처")
    remark: str = Field(..., description="비고")


class JbHistResponse(BaseModel):
    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[JbHistItem] = Field(
        default_factory=list,
        description="실적현황 목록",
    )
