"""Material issue contracts verified against the existing KSTD procedures."""
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Code = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
Location = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]
IssueNumber = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=15)]
Status = Literal["N", "P", "C"]

INSERT_EXAMPLE = {"rqstItmNo": "DO261028-0001", "inaudDt": "2026-10-28", "locCd": "100",
                  "items": [{"rqstItmSeq": 1, "outQty": 6}, {"rqstItmSeq": 2, "outQty": 2}]}


class CommItmOutIssueItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rqstItmSeq: int = Field(strict=True, ge=1, le=999, description="청구상세 저장키. rn이 아님")
    outQty: int = Field(strict=True, ge=1, le=2147483647, description="이번 출고수량. 정수만 허용")


class CommItmOutIssueInput(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [INSERT_EXAMPLE]})
    rqstItmNo: Code
    inaudDt: date = Field(ge=date(1753, 1, 1), description="출고일자 YYYY-MM-DD")
    locCd: Location
    items: list[CommItmOutIssueItem] = Field(min_length=1, max_length=999)

    @model_validator(mode="after")
    def unique_sequences(self):
        keys = [item.rqstItmSeq for item in self.items]
        if len(set(keys)) != len(keys):
            raise ValueError("청구상세 순번은 중복될 수 없습니다.")
        return self


class CommItmOutMasterRow(BaseModel):
    rn: int
    chnlCd: str
    rqstItmNo: str
    rqstDt: date | None
    rqstDeptId: str | None
    rqstUsrId: str | None
    itmCnt: int
    outItmCnt: int
    rqstQty: Decimal
    outQty: Decimal
    rmnQty: Decimal
    outSts: Status
    outStsNm: str


class CommItmOutDetailRow(BaseModel):
    rn: int
    chnlCd: str
    rqstItmNo: str
    rqstItmSeq: int
    rqstItmCd: str | None
    itmNm: str | None
    itmSzNm: str | None
    uomCd: str | None
    rqstItmQty: Decimal = Field(description="원 청구수량. 읽기 전용")
    outQty: Decimal = Field(description="기존 누적 출고수량. 이번 출고수량 입력에 재사용하지 않음")
    rmnQty: Decimal = Field(description="청구잔량. 읽기 전용")
    rqstItmRsn: str | None
    rqstItmRmk: str | None
    outSts: Status
    outStsNm: str
    outPossFlg: Literal["Y", "N"] = Field(description="청구잔량 기준 추가 출고 가능 여부. 재고 충분 여부가 아님")


class CommItmOutHistoryRow(BaseModel):
    rn: int
    chnlCd: str
    insrlNo: str
    insrlSeq: int
    inaudDt: date | None
    rqstItmNo: str
    rqstItmSeq: int | None
    itmCd: str | None
    itmNm: str | None
    itmSzNm: str | None
    uomCd: str | None
    inaudQty: Decimal
    locCd: str | None
    inaudRmk: str | None
    clzFlg: str | None
    rqstEmpeId: str | None
    areaCd: str | None
    inaudClzDt: datetime | None
    creUsrId: str | None
    creDt: datetime | None
    updUsrId: str | None
    updDt: datetime | None
    rqstDt: date | None = Field(default=None, description="청구일자. 조회 SQL 보완 적용 전 또는 원 청구 누락 시 null")
    itmGrpNm: str | None = Field(default=None, description="품목분류명: ITM_GRP_CLSS_CD → 공통코드 L-001의 현재 유효 명칭")
    rqstItmQty: Decimal | None = Field(default=None, description="청구상세의 청구수량")
    rmnQty: Decimal | None = Field(default=None, description="조회 시점 청구수량 - 전체 IBM 누적출고수량. 회차별 수량이 아님")
    rqstItmRsn: str | None = Field(default=None, description="청구상세의 청구사유")
    rqstDeptId: str | None = Field(default=None, description="청구마스터 요청부서 ID")
    rqstUsrId: str | None = Field(default=None, description="청구마스터 요청자 ID. 수불 rqstEmpeId와 구분")
    rqstItmRmk: str | None = Field(default=None, description="화면 비고: 청구상세 RQST_ITM_RMK. 수불 inaudRmk와 구분")


class CommItmOutListResult(BaseModel):
    rtnCd: Literal["OK"] = "OK"
    rtnMsg: str = "조회 성공"


class CommItmOutMasterListResult(CommItmOutListResult):
    data: list[CommItmOutMasterRow]


class CommItmOutDetailListResult(CommItmOutListResult):
    data: list[CommItmOutDetailRow]


class CommItmOutHistoryListResult(CommItmOutListResult):
    data: list[CommItmOutHistoryRow]


class CommItmOutIssueResult(BaseModel):
    rtnCd: Literal["OK"]
    rtnMsg: str
    insrlNo: IssueNumber
    rqstItmNo: Code
    outItmCnt: int = Field(ge=1, le=999)
    totalOutQty: Decimal


class CommItmOutDeleteResult(BaseModel):
    rtnCd: Literal["OK"]
    rtnMsg: str
    insrlNo: IssueNumber
    insrlSeq: int = Field(ge=1, le=99999)
    rqstItmNo: Code
    rqstItmSeq: int = Field(ge=1, le=99999)
    delOutQty: Decimal
    delMastCnt: Literal[0, 1]


# Documentation examples only; runtime responses always come from SQL.
MASTER_EXAMPLE = {"rtnCd": "OK", "rtnMsg": "조회 성공", "data": [{
    "rn": 1, "chnlCd": "C250915-SY", "rqstItmNo": "DO261028-0001", "rqstDt": "2026-10-29",
    "rqstDeptId": "61230", "rqstUsrId": "SY", "itmCnt": 2, "outItmCnt": 0,
    "rqstQty": "20.0000000000000", "outQty": "0.0000000000000", "rmnQty": "20.0000000000000",
    "outSts": "N", "outStsNm": "미출고"}]}
DETAIL_EXAMPLE = {"rtnCd": "OK", "rtnMsg": "조회 성공", "data": [{
    "rn": 1, "chnlCd": "C250915-SY", "rqstItmNo": "DO261028-0001", "rqstItmSeq": 1,
    "rqstItmCd": "PRD-PRS-001", "itmNm": "프론트 브라켓 LH", "itmSzNm": "1.6T × 120 × 180", "uomCd": "005",
    "rqstItmQty": "15.0000000000000", "outQty": "0.0000000000000", "rmnQty": "15.0000000000000",
    "rqstItmRsn": "생산 테스트", "rqstItmRmk": "", "outSts": "N", "outStsNm": "미출고", "outPossFlg": "Y"}]}
HISTORY_EXAMPLE = {"rtnCd": "OK", "rtnMsg": "조회 성공", "data": [{
    "rn": 1, "chnlCd": "C250915-SY", "insrlNo": "O261028-0001", "insrlSeq": 1, "inaudDt": "2026-10-28",
    "rqstItmNo": "DO261028-0001", "rqstItmSeq": 1, "itmCd": "PRD-PRS-001", "itmNm": "프론트 브라켓 LH",
    "itmSzNm": "1.6T × 120 × 180", "uomCd": "005", "inaudQty": "1.00000", "locCd": "100",
    "inaudRmk": "마감 예시", "clzFlg": "Y", "rqstEmpeId": "SY", "areaCd": "001", "inaudClzDt": "2026-10-28T16:00:00",
    "creUsrId": "SY", "creDt": "2026-10-28T15:03:30", "updUsrId": "SY", "updDt": "2026-10-28T15:03:30",
    "rqstDt": "2026-10-29", "itmGrpNm": "완제품", "rqstItmQty": "15.0000000000000", "rmnQty": "9.0000000000000",
    "rqstItmRsn": "생산 테스트", "rqstDeptId": "61230", "rqstUsrId": "SY", "rqstItmRmk": "청구 비고 예시"}]}
ISSUE_EXAMPLE = {"rtnCd": "OK", "rtnMsg": "자재청구 출고가 완료되었습니다.", "insrlNo": "O261028-0002",
                 "rqstItmNo": "DO261028-0001", "outItmCnt": 2, "totalOutQty": "8.00000"}
DELETE_EXAMPLE = {"rtnCd": "OK", "rtnMsg": "자재청구 출고이력이 삭제되었습니다.", "insrlNo": "O261028-0001",
                  "insrlSeq": 1, "rqstItmNo": "DO261028-0001", "rqstItmSeq": 1, "delOutQty": "1.00000", "delMastCnt": 1}
