from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.man.jb_list_schema import (
    JbListItem,
    JbListResponse,
)


class JbListService:

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        prod_ord_no: str,
        rout_cd: str,
        proc_lot_no: str | None = None,
    ) -> JbListResponse:

        # Swagger / Front 에서 "null", "", "None" 문자열로 넘어오는 경우 SQL NULL 처리
        if proc_lot_no is not None:
            proc_lot_no = proc_lot_no.strip()

            if proc_lot_no == "" or proc_lot_no.lower() in ("null", "none", "undefined"):
                proc_lot_no = None

        sql = text("""
            EXEC dbo.SP_JB_LIST
                 @CHNL_CD     = :chnl_cd,
                 @PROD_ORD_NO = :prod_ord_no,
                 @ROUT_CD     = :rout_cd,
                 @PROC_LOT_NO = :proc_lot_no
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "prod_ord_no": prod_ord_no,
                "rout_cd": rout_cd,
                "proc_lot_no": proc_lot_no,
            },
        )

        rows = result.fetchall()

        data = [
            JbListItem(
                rn=row.RN,
                prodOrdNo=row.PROD_ORD_NO,
                prodOrdSeq=row.PROD_ORD_SEQ,
                procLotNo=row.PROC_LOT_NO,

                itmCd=row.ITM_CD,
                itmNm=row.ITM_NM,

                routCd=row.ROUT_CD,
                routNm=row.ROUT_NM,
                routSeq=row.ROUT_SEQ,

                prodClssCd=row.PROD_CLSS_CD,
                prodClssNm=row.PROD_CLSS_NM,

                chnlCd=row.CHNL_CD,

                makeDt=row.MAKE_DT,
                makeEndDt=row.MAKE_END_DT,

                locCd=row.LOC_CD,
                locNm=row.LOC_NM,

                makeUsrId=row.MAKE_USR_ID,
                makeUsrNm=row.MAKE_USR_NM,

                itmQty=row.ITM_QTY,

                eqNo=row.EQ_NO,
                eqNm=row.EQ_NM,

                moldNo=row.MOLD_NO,
                moldNm=row.MOLD_NM,

                routItmCd=row.ROUT_ITM_CD,
                custItmCd=row.CUST_ITM_CD,

                clzFlg=row.CLZ_FLG,

                n2ndRoutRmk=row.N2ND_ROUT_RMK,
            )
            for row in rows
        ]

        return JbListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )