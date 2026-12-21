from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class InaudTmpHistItem(BaseModel):
    """
    발주 가입고 내역 한 건
    """

    rn: int = Field(..., description="순번")
    inaudDt: str | None = Field(default=None, description="가입고일자")
    inaudTmpNm: str | None = Field(default=None, description="가입고번호 및 순번")
    coNm: str | None = Field(default=None, description="거래처명")
    itmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")
    uomNm: str | None = Field(default=None, description="단위명")
    purQty: Decimal | None = Field(default=None, description="발주수량")
    itmQty: Decimal | None = Field(default=None, description="가입고수량")
    rmnItmQty: Decimal | None = Field(default=None, description="가입고 잔량")
    impItmPrc: Decimal | None = Field(default=None, description="가입고 단가")
    impItmAmt: Decimal | None = Field(default=None, description="가입고 금액")
    locNm: str | None = Field(default=None, description="창고명")
    purOrdNm: str | None = Field(default=None, description="발주번호 및 순번")
    itmRmk: str | None = Field(default=None, description="가입고 비고")
    inspQty: Decimal | None = Field(default=None, description="검사수량")
    badQty: Decimal | None = Field(default=None, description="불량수량")
    okFlg: str | None = Field(default=None, description="합격 여부")
    inspFlg: str | None = Field(default=None, description="검사 상태")
    inFlg: str | None = Field(default=None, description="입고 여부")
    coCd: str | None = Field(default=None, description="거래처코드")
    locCd: str | None = Field(default=None, description="창고코드")
    n1stItmGrpNm: str | None = Field(default=None, description="품목 대그룹명")
    mtrlNmNm: str | None = Field(default=None, description="품목군명")
    mtrlNmCd: str | None = Field(default=None, description="품목군코드")
    itmWgt: Decimal | None = Field(default=None, description="품목 중량")
    uomCd: str | None = Field(default=None, description="단위코드")
    creUsrId: str = Field(..., description="등록 사용자 ID")
    creUsrNm: str | None = Field(default=None, description="등록 사용자명")
    creDt: str | None = Field(default=None, description="등록일시")
    itmLocNm: str | None = Field(default=None, description="품목 위치명")
    inspNo: str | None = Field(default=None, description="검사번호")
    coMakeNo: str | None = Field(default=None, description="거래처 제조번호")
    mtrlMakeDt: datetime | None = Field(default=None, description="자재 제조일자")
    mtrlExpDy: int | None = Field(default=None, description="자재 유효기간 일수")
    batchCd: str | None = Field(default=None, description="배치코드")
    areaCd: str | None = Field(default=None, description="사업장/영역코드")
    areaNm: str | None = Field(default=None, description="사업장/영역명")
    purOrdNo: str | None = Field(default=None, description="발주번호")
    purOrdSeq: Decimal | None = Field(default=None, description="발주 상세 순번")
    inaudTmpNo: str = Field(..., description="가입고번호")
    inaudTmpSeq: Decimal = Field(..., description="가입고순번")


class InaudTmpHistResponse(BaseModel):
    """
    발주 가입고 내역 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudTmpHistItem] = Field(
        default_factory=list,
        description="등록된 발주 가입고 내역",
    )
