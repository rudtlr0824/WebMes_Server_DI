from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class SalRtnStatusListItem(BaseModel):
    model_config = {'json_schema_extra': {'example': {'rn': 2, 'rtnNo': 'QC261021-0001', 'rtnSeq': 1, 'rtnDt': '2026-10-21', 'areaCd': '100', 'coNo': 'PRS-C001', 'coNm': '세림오토모텍', 'rtnUsrId': 'SY', 'mastRtnRmk': '판매출고 반품등록 테스트', 'orgInsrlNo': 'O261020-0001', 'orgInsrlSeq': '1', 'orgInaudDt': '2026-10-20', 'orgOutQty': '10.00000', 'orgLocCd': '300', 'slRlseNo': 'S261007-0002', 'slRlseSeq': '1', 'itmCd': 'PRD-PRS-001', 'itmNm': '프론트 브라켓 LH', 'itmSzNm': '1.6T × 120 × 180', 'rtnQty': '2.00000', 'rtnPrc': '10000.000', 'rtnSupplyAmt': '20000.000', 'rtnTaxAmt': '0.000', 'rtnAmt': '20000.000', 'rtnRsnCd': None, 'rtnRsn': '제품 불량 반품수량 2개로 변경', 'rtnRmk': '반품수정 기능 테스트', 'rtnSt': 'A', 'rtnStNm': '승인완료', 'rtnLocCd': '100', 'rtnInaudNo': 'I261021-0002', 'rtnInaudSeq': '1', 'aprvUsrId': 'SY', 'aprvDt': '2026-10-21 18:54:32', 'creUsrId': 'SY', 'creDt': '2026-10-21T17:27:07.360000', 'updUsrId': 'SY', 'updDt': '2026-10-21T18:54:32.643000', 'orgLotNo': '실제LOT번호', 'rtnInaudDt': '2026-10-21'}}}

    rn: int | None = Field(default=None, description="행 번호")
    rtnNo: str | None = Field(default=None, description="반품 번호")
    rtnSeq: int | None = Field(default=None, description="반품 순번")
    rtnDt: str | None = Field(default=None, description="반품 일시")
    areaCd: str | None = Field(default=None, description="영업지역 코드")
    coNo: str | None = Field(default=None, description="거래처 번호")
    coNm: str | None = Field(default=None, description="거래처 명칭")
    rtnUsrId: str | None = Field(default=None, description="반품 사용자 ID")
    mastRtnRmk: str | None = Field(default=None, description="마스터 반품 비고")
    orgInsrlNo: str | None = Field(default=None, description="원본 출고 번호")
    orgInsrlSeq: Decimal | None = Field(default=None, description="원본 출고 순번")
    orgInaudDt: str | None = Field(default=None, description="원본 수불 일시")
    orgOutQty: Decimal | None = Field(default=None, description="원본 출고 수량")
    orgLocCd: str | None = Field(default=None, description="원본 창고 코드")
    slRlseNo: str | None = Field(default=None, description="판매 수주 번호")
    slRlseSeq: Decimal | None = Field(default=None, description="판매 수주 순번")
    itmCd: str | None = Field(default=None, description="품목 코드")
    itmNm: str | None = Field(default=None, description="품목 명칭")
    itmSzNm: str | None = Field(default=None, description="품목 SZ 명칭")
    rtnQty: Decimal | None = Field(default=None, description="반품 수량")
    rtnPrc: Decimal | None = Field(default=None, description="반품 단가")
    rtnSupplyAmt: Decimal | None = Field(default=None, description="반품 공급가 금액")
    rtnTaxAmt: Decimal | None = Field(default=None, description="반품 부가세 금액")
    rtnAmt: Decimal | None = Field(default=None, description="반품 금액")
    rtnRsnCd: str | None = Field(default=None, description="반품 사유 코드")
    rtnRsn: str | None = Field(default=None, description="반품 사유")
    rtnRmk: str | None = Field(default=None, description="반품 비고")
    rtnSt: str | None = Field(default=None, description="반품 상태")
    rtnStNm: str | None = Field(default=None, description="반품 상태 명칭")
    rtnLocCd: str | None = Field(default=None, description="반품 창고 코드")
    rtnInaudNo: str | None = Field(default=None, description="반품 수불 번호")
    rtnInaudSeq: Decimal | None = Field(default=None, description="반품 수불 순번")
    aprvUsrId: str | None = Field(default=None, description="승인 사용자 ID")
    aprvDt: str | None = Field(default=None, description="승인 일시")
    creUsrId: str | None = Field(default=None, description="등록 사용자 ID")
    creDt: datetime | None = Field(default=None, description="등록 일시")
    updUsrId: str | None = Field(default=None, description="수정 사용자 ID")
    updDt: datetime | None = Field(default=None, description="수정 일시")
    orgLotNo: str | None = Field(None, description="원출고 LOT 번호")
    rtnInaudDt: str | None = Field(None, description="RBS 입고일자")

