from decimal import Decimal

from pydantic import BaseModel, Field


class QltSlOutInspListItem(BaseModel):
    """
    출하검사(출하 상세) 목록 한 건
    """

    slRlseDt: str | None = Field(default=None, description="출하일자")
    slRlseNo: str | None = Field(default=None, description="출하번호")
    slRlseSeq: int | None = Field(default=None, description="출하순번")
    rlseCmdNo: str | None = Field(default=None, description="출하지시번호")
    slCoCd: str | None = Field(default=None, description="거래처코드")
    coNm: str | None = Field(default=None, description="거래처명")
    slItmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")
    uomCd: str | None = Field(default=None, description="단위코드")
    uomNm: str | None = Field(default=None, description="단위명")
    slItmQty: Decimal | None = Field(default=None, description="출하수량")
    badQty: Decimal | None = Field(default=None, description="불량수량")
    inspNo: str | None = Field(default=None, description="검사번호")
    mtrlMakeDt: str | None = Field(default=None, description="제조일자")
    mtrlExpDy: int | None = Field(default=None, description="유효기간(일)")
    lotNo: str | None = Field(default=None, description="LOT 번호")
    inspDt: str | None = Field(default=None, description="검사일자")
    inspFlg: str | None = Field(default=None, description="검사결과 (Y/N)")
    gbn: str | None = Field(default=None, description="검사결과명 (합격/불합격/시험중)")
    okFlg: str | None = Field(default=None, description="확인여부")
    slItmRmk: str | None = Field(default=None, description="비고")


class QltSlOutInspListResponse(BaseModel):
    """
    출하검사(출하 상세) 목록 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[QltSlOutInspListItem] = Field(
        default_factory=list,
        description="출하검사 목록",
    )
