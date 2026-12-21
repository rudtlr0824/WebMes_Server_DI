"""Contracts verified against KSTD's eight material request procedures."""
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Code = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
Sequence = Annotated[int, Field(strict=True, ge=1, le=999)]
Quantity = Annotated[Decimal, Field(gt=0, max_digits=25, decimal_places=13, allow_inf_nan=False)]


class RequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class MasterInput(RequestModel):
    rqstDt: date = Field(ge=date(1753, 1, 1), description="청구일자. 저장 컬럼 SQL DATETIME의 최소일 1753-01-01 이상")
    rqstDeptId: Code = Field(description="화면에서 선택한 요청부서 ID")
    rqstUsrId: Code = Field(description="화면에서 선택한 요청자 ID (로그인 사용자와 다를 수 있음)")


class MasterUpdate(MasterInput):
    rqstItmNo: Code


class DetailInput(RequestModel):
    rqstItmCd: Code
    rqstItmQty: Quantity = Field(description="0 초과 NUMERIC(25,13). 정밀도 보존을 위해 문자열 전달 권장")
    rqstItmRsn: str | None = Field(default=None, max_length=500)
    rqstItmRmk: str | None = Field(default=None, max_length=500)


class DetailInsert(DetailInput):
    rqstItmNo: Code


class DetailChange(DetailInput):
    rqstItmSeq: Sequence


class DetailUpdate(DetailChange):
    rqstItmNo: Code


class DetailDelete(RequestModel):
    rqstItmSeq: Sequence


class BatchInput(MasterInput):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [
        {"rqstItmNo": None, "rqstDt": "2026-10-29", "rqstDeptId": "61230", "rqstUsrId": "SY",
         "insertItems": [{"rqstItmCd": "PRD-PRS-001", "rqstItmQty": "3.0000000000000", "rqstItmRsn": "생산 테스트", "rqstItmRmk": ""}],
         "updateItems": [], "deleteItems": []},
        {"rqstItmNo": "DO261028-0001", "rqstDt": "2026-10-29", "rqstDeptId": "61230", "rqstUsrId": "SY",
         "insertItems": [], "updateItems": [{"rqstItmSeq": 1, "rqstItmCd": "PRD-PRS-001", "rqstItmQty": "15", "rqstItmRsn": None, "rqstItmRmk": "수정"}],
         "deleteItems": []},
    ]})
    rqstItmNo: Code | None = Field(default=None, description="신규는 null, 수정은 기존 청구번호")
    insertItems: list[DetailInput] = Field(default_factory=list)
    updateItems: list[DetailChange] = Field(default_factory=list)
    deleteItems: list[DetailDelete] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_changes(self):
        if self.rqstItmNo is None and (not self.insertItems or self.updateItems or self.deleteItems):
            raise ValueError("신규 청구서는 추가 품목이 최소 1건 필요하며 수정·삭제 항목은 허용하지 않습니다.")
        sequences = [row.rqstItmSeq for row in [*self.updateItems, *self.deleteItems]]
        if len(sequences) != len(set(sequences)):
            raise ValueError("수정·삭제 상세 순번은 요청 전체에서 중복될 수 없습니다.")
        return self


class WriteResult(BaseModel):
    rtnCd: Literal["OK"]
    rtnMsg: str
    rqstItmNo: Code


class DetailResult(WriteResult):
    rqstItmSeq: int = Field(ge=1, le=999)


class DeleteResult(WriteResult):
    delDtlCnt: int = Field(ge=0)


class BatchResult(WriteResult):
    insertedItems: list[DetailResult]
    updatedItems: list[DetailResult]
    deletedItems: list[DetailResult]


class MasterRow(BaseModel):
    rn: int
    chnlCd: str
    rqstItmNo: str
    rqstDt: date | None
    rqstDeptId: str | None
    rqstUsrId: str | None
    creUsrId: str
    creDt: datetime
    updUsrId: str
    updDt: datetime


class DetailRow(BaseModel):
    rn: int
    chnlCd: str
    rqstItmNo: str
    rqstItmSeq: int
    rqstItmCd: str | None
    itmNm: str | None
    uomCd: str | None
    itmSzNm: str | None
    rqstItmQty: Decimal | None
    rqstItmRsn: str | None
    rqstItmRmk: str | None
    rqstOutQty: int = Field(description="읽기 전용 불출수량")
    editableFlg: Literal["Y", "N"] = Field(description="N이면 SQL에서 수정·삭제 차단")
    rqstDeptId: str | None
    rqstUsrId: str | None
    creUsrId: str
    creDt: datetime
    updUsrId: str
    updDt: datetime


class MasterListResult(BaseModel):
    rtnCd: Literal["OK"] = "OK"
    rtnMsg: str = "조회 성공"
    data: list[MasterRow]


class DetailListResult(BaseModel):
    rtnCd: Literal["OK"] = "OK"
    rtnMsg: str = "조회 성공"
    data: list[DetailRow]
