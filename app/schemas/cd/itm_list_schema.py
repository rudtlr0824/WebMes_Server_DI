from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ItmListResponse(BaseModel):
    chnlCd: str
    itmCd: str
    itmNm: Optional[str] = None
    carItmNm: Optional[str] = None
    carTpNm: Optional[str] = None
    prodLocCd: Optional[str] = None
    prodLocNm: Optional[str] = None
    itmGrpClssCd: Optional[str] = None
    itmGrpClssNm: Optional[str] = None
    n1stItmGrpCd: Optional[str] = None
    n1stItmGrpNm: Optional[str] = None
    n2ndItmGrpCd: Optional[str] = None
    n2ndItmGrpNm: Optional[str] = None
    itmSzNm: Optional[str] = None
    itmLocCd: Optional[str] = None
    itmLocNm: Optional[str] = None
    subItmCd: Optional[str] = None
    sumItmNm: Optional[str] = None
    uomCd: Optional[str] = None
    uomNm: Optional[str] = None
    itmOrdCd: Optional[str] = None
    itmOrdNm: Optional[str] = None
    uomWgt: float = 0
    sfstkQty: float = 0
    ldTmVal: float = 0
    lotVal: float = 0
    stoTmVal: Optional[float] = None
    tactTmVal: Optional[float] = None
    cycTmVal: Optional[float] = None
    creDt: Optional[datetime] = None
    moqQty: Optional[float] = None
    abcCd: Optional[str] = None
    abcNm: Optional[str] = None
    actInspCd: Optional[str] = None
    actInspNm: Optional[str] = None
    qltyInspCd: Optional[str] = None
    qltyInspNm: Optional[str] = None
    itmDesc: Optional[str] = None
    actInspFlg: Optional[str] = None
    deltFlg: Optional[str] = None

    # 아래는 나중에 사용할 수 있는 컬럼
    itmPlsteNo: Optional[str] = None
    itmPlsteFileNm: Optional[str] = None
    itmPlsteFile: Optional[str] = None
    itmStdFile: Optional[str] = None
    itmStdFileNm: Optional[str] = None
    mtrlNmCd: Optional[str] = None
    bodLenVal: Optional[int] = None
    scrwLenCd: Optional[str] = None
    mdPerQty: Optional[str] = None
    pkPerQty: Optional[str] = None
    maxTorVal: Optional[float] = None
    minTorVal: Optional[float] = None
    inspItmGrpCd: Optional[str] = None
    inspItmGrpNm: Optional[str] = None
    uomRunWgt: Optional[float] = None
    prodRgstDt: Optional[str] = None
    hdLenCd: Optional[str] = None
    scrwBodLenVal: Optional[int] = None
    skinHdlCd: Optional[str] = None
    itmLen: Optional[float] = None

    class Config:
        from_attributes = True