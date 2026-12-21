from pydantic import BaseModel, Field


class RqstDetailItem(BaseModel):
    creUsrNm: str
    creDt: str
    updDt: str | None
    subjDesc: str
    ntcAnsDesc: str | None
    ansUsrId: str | None = Field(
        None,
        description="답변 작성자 ID",
        examples=["admin"],
    )
    ansUsrNm: str | None = Field(
        None,
        description="답변 작성자명",
        examples=["관리자"],
    )
    ansCreDt: str | None = Field(
        None,
        description="답변 최초 작성일시",
        examples=["2026-10-14"],
    )
    ansUpdDt: str | None = Field(
        None,
        description="답변 최종 수정일시",
        examples=["2026-10-14"],
    )
    ntcStsCd: str | None
    ntcStsNm: str | None
    hasFile: bool = False
    fileNm: str | None = None
    downloadUrl: str | None = None


class RqstDetailResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: RqstDetailItem | None
