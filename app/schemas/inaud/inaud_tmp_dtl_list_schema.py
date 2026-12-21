from decimal import Decimal

from pydantic import BaseModel, Field


class InaudTmpDtlListItem(BaseModel):
    """
    발주 가입고 품목 상세 한 건
    """

    rn: int = Field(..., description="순번")
    chnlCd: str = Field(..., description="채널코드")
    purDt: str | None = Field(default=None, description="발주일자")
    purOrdNm: str | None = Field(default=None, description="발주번호 및 순번")
    itmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")
    uomNm: str | None = Field(default=None, description="단위명")
    inspFlg: str = Field(..., description="검사 유무 표시명")
    purQty: Decimal | None = Field(default=None, description="발주수량")
    purRmnQty: Decimal | None = Field(default=None, description="가입고 가능 잔량")
    purInQty: Decimal | None = Field(default=None, description="현재 업무 기준 입고수량")
    coUtPrc: Decimal | None = Field(default=None, description="거래처 단가")
    purAmt: Decimal | None = Field(default=None, description="발주 금액")
    purItmRmk: str | None = Field(default=None, description="발주 품목 비고")
    n1stItmGrpNm: str | None = Field(default=None, description="품목 대그룹명")
    mtrlNmNm: str | None = Field(default=None, description="품목군명")
    coCd: str | None = Field(default=None, description="거래처코드")
    actInspFlg: str | None = Field(default=None, description="원본 검사 여부")
    purOrdNo: str = Field(..., description="발주번호")
    purOrdSeq: Decimal = Field(..., description="발주 상세 순번")


class InaudTmpDtlListResponse(BaseModel):
    """
    발주 가입고 품목 상세 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudTmpDtlListItem] = Field(
        default_factory=list,
        description="가입고 가능한 발주 품목 상세 목록",
    )
