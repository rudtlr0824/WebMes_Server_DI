from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class SalRtnIgsListItem(BaseModel):
    model_config = {'json_schema_extra': {'example': {'rn': 1, 'insrlNo': 'O261020-0001', 'insrlSeq': '1', 'inaudDt': '2026-10-20', 'areaCd': '100', 'coNo': 'PRS-C001', 'coNm': '세림오토모텍', 'slRlseNo': 'S261007-0002', 'slRlseSeq': '1', 'itmCd': 'PRD-PRS-001', 'itmNm': '프론트 브라켓 LH', 'itmSzNm': '1.6T × 120 × 180', 'outQty': '10.00000', 'outPrc': '10000.00', 'outAmt': '100000.00', 'outLocCd': '300', 'lotNo': '실제LOT번호', 'rtnQty': '2.00000', 'waitQty': '2.00000', 'aprvQty': '0.00000', 'rtnAvailQty': '8.00000'}}}

    rn: int | None = Field(default=None, description="행 번호")
    insrlNo: str | None = Field(default=None, description="출고 번호")
    insrlSeq: Decimal | None = Field(default=None, description="출고 순번")
    inaudDt: str | None = Field(default=None, description="수불 일시")
    areaCd: str | None = Field(default=None, description="영업지역 코드")
    coNo: str | None = Field(default=None, description="거래처 번호")
    coNm: str | None = Field(default=None, description="거래처 명칭")
    slRlseNo: str | None = Field(default=None, description="판매 수주 번호")
    slRlseSeq: Decimal | None = Field(default=None, description="판매 수주 순번")
    itmCd: str | None = Field(default=None, description="품목 코드")
    itmNm: str | None = Field(default=None, description="품명 (동일 채널 TB_CD_ITM 조회)", examples=["프론트 브라켓 LH"])
    itmSzNm: str | None = Field(default=None, description="품목 규격 (동일 채널 TB_CD_ITM 조회)", examples=["1.6T × 120 × 180"])
    outQty: Decimal | None = Field(default=None, description="출고 수량")
    outPrc: Decimal | None = Field(default=None, description="출고 단가")
    outAmt: Decimal | None = Field(default=None, description="출고 금액")
    outLocCd: str | None = Field(default=None, description="출고 창고 코드")
    lotNo: str | None = Field(default=None, description="LOT 번호")
    rtnQty: Decimal | None = Field(default=None, description="반품 수량")
    waitQty: Decimal | None = Field(default=None, description="승인대기 수량")
    aprvQty: Decimal | None = Field(default=None, description="승인 수량")
    rtnAvailQty: Decimal | None = Field(default=None, description="반품 가능 수량")
