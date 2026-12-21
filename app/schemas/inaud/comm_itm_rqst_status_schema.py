from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class CommItmRqstStatusRow(BaseModel):
    rn: int
    rqstDt: date | None
    rqstItmNo: str
    rqstItmSeq: int
    insrlNo: str | None = Field(description="불출이력이 없으면 null")
    insrlSeq: int | None = Field(description="불출이력이 없으면 null. rn과 다른 저장키")
    itmGrpNm: str | None
    itmCd: str | None
    itmNm: str | None
    itmSzNm: str | None
    rqstItmQty: Decimal = Field(description="청구수량. Decimal 문자열")
    inaudQty: Decimal = Field(description="해당 회차 불출수량. 불출이력이 없으면 0")
    rmnQty: Decimal = Field(description="전체 IBM 누적 불출을 차감한 조회시점 현재 잔량. 회차별로 재계산하지 않음")
    rqstItmRsn: str | None
    rqstDeptId: str | None
    rqstUsrId: str | None
    rqstItmRmk: str | None = Field(description="청구상세 비고")


class CommItmRqstStatusResponse(BaseModel):
    rtnCd: Literal["OK"] = "OK"
    rtnMsg: str = "조회 성공"
    data: list[CommItmRqstStatusRow]


STATUS_EXAMPLE = {"rtnCd": "OK", "rtnMsg": "조회 성공", "data": [{
    "rn": 1, "rqstDt": "2026-10-29", "rqstItmNo": "DO261028-0001", "rqstItmSeq": 1,
    "insrlNo": "O261030-0001", "insrlSeq": 1, "itmGrpNm": "제품", "itmCd": "PRD-PRS-001",
    "itmNm": "프론트 브라켓 LH", "itmSzNm": "1.6T × 120 × 180", "rqstItmQty": "15.0000000000000",
    "inaudQty": "3.00000", "rmnQty": "7.0000000000000", "rqstItmRsn": "생산 테스트",
    "rqstDeptId": "61230", "rqstUsrId": "SY", "rqstItmRmk": "청구 비고 예시"}]}
