
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.cd.cd_itm_call_schema import (
    CdItmCallItem,
    CdItmCallResponse,
)


class CdItmCallService:

    @staticmethod
    def get_cd_itm_call(
        *,
        db: Session,
        chnl_cd: str,
    ) -> CdItmCallResponse:

        sql = text("""
            EXEC dbo.SP_CD_ITM_CALL
                 @CHNL_CD = :chnl_cd
        """)

        rows = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
            }
        ).mappings().all()

        items = [
            CdItmCallItem(
                itmGrpClssCd=row.get("ITM_GRP_CLSS_CD"),
                clssDesc=row.get("CLSS_DESC"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                n1stItmGrpCd=row.get("N1ST_ITM_GRP_CD"),
                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                n2ndItmGrpCd=row.get("N2ND_ITM_GRP_CD"),
                n2ndItmGrpNm=row.get("N2ND_ITM_GRP_NM"),
                deltFlg=row.get("DELT_FLG"),
            )
            for row in rows
        ]

        return CdItmCallResponse(
            rtnCd="OK",
            rtnMsg="정상조회되었습니다.",
            data=items,
        )