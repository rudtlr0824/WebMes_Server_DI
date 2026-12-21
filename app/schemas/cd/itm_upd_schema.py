from pydantic import BaseModel
from datetime import datetime


class ItmUpdRequest(BaseModel):
    itmCd: str
    itmNm: str | None = None
    carItmNm: str | None = None
    prodLocCd: str | None = None
    itmGrpClssCd: str | None = None
    n1stItmGrpCd: str | None = None
    n2ndItmGrpCd: str | None = None
    itmSzNm: str | None = None
    itmLocCd: str | None = None
    subItmCd: str | None = None
    uomCd: str | None = None
    itmOrdCd: str | None = None

    uomWgt: float | None = 0
    sfstkQty: float | None = 0
    ldTmVal: float | None = 0
    lotVal: float | None = 0
    stoTmVal: float | None = None
    tactTmVal: float | None = None
    cycTmVal: float | None = None
    moqQty: int | None = 0

    abcCd: str | None = None
    actInspCd: str | None = None
    qltyInspCd: str | None = None
    itmDesc: str | None = None
    actInspFlg: str | None = "N"
    deltFlg: str | None = "N"

    itmPlsteNo: str | None = None
    itmPlsteFileNm: str | None = None
    itmPlsteFile: str | None = None  # base64, None이면 기존 파일 유지
    itmStdFile: str | None = None    # base64, None이면 기존 파일 유지
    itmStdFileNm: str | None = None

    mtrlNmCd: str | None = None
    bodLenVal: int | None = None
    scrwLenCd: str | None = None
    mdPerQty: str | None = None
    pkPerQty: str | None = None
    maxTorVal: float | None = None
    minTorVal: float | None = None
    inspItmGrpCd: str | None = None
    uomRunWgt: float | None = 0
    prodRgstDt: datetime | None = None
    hdLenCd: str | None = None
    scrwBodLenVal: int | None = None
    skinHdlCd: str | None = None
    itmLen: float | None = None


class ItmUpdResponse(BaseModel):
    rtnCd: str
    rtnMsg: str