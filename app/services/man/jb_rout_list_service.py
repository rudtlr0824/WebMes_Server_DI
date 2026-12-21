from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List

from app.schemas.man.jb_rout_list_schema import (
    JbRoutItem,
    JbRoutListResponse,
)


class JbRoutListService:

    @staticmethod
    def get_jb_rout_list(
        *,
        db: Session,
        chnl_cd: str,
        prod_ord_no: str,   
        proc_lot_no: str | None,
    ) -> JbRoutListResponse:

        sql = text("""
            EXEC dbo.SP_JB_ROUT_LIST
                 @CHNL_CD     = :chnl_cd,
                 @PROD_ORD_NO = :prod_ord_no,
                 @PROC_LOT_NO = :proc_lot_no
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "prod_ord_no": prod_ord_no,
                "proc_lot_no": proc_lot_no,
            },
        )

        rows = result.fetchall()

        data: List[JbRoutItem] = []
        for row in rows:
            data.append(
                JbRoutItem(
                    rn=row.RN,
                    prodOrdNo=row.PROD_ORD_NO,
                    gbn=row.GBN,
                    procLotNo=row.PROC_LOT_NO,
                    routCd=row.ROUT_CD,
                    routNm=row.ROUT_NM,
                    routSeq=row.ROUT_SEQ,
                    prodClssCd=row.PROD_CLSS_CD,
                    prodClssNm=row.PROD_CLSS_NM,
                    chnlCd=row.CHNL_CD,
                    clzFlg=row.CLZ_FLG,
                    routItmCd=row.ROUT_ITM_CD,
                    n1stItmGrpNm=row.N1ST_ITM_GRP_NM,
                )
            )

        return JbRoutListResponse(
            rtnCd="OK",
            rtnMsg="조회 성공",
            data=data,
        )