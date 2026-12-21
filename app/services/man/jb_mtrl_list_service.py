from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.man.jb_mtrl_list_schema import (
    JbMtrlItem,
    JbMtrlListResponse,
)


class JbMtrlListService:

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        lot_div_no: str,
    ) -> JbMtrlListResponse:

        sql = text("""
            EXEC dbo.SP_JB_MTRL_LIST
                 @CHNL_CD    = :chnl_cd,
                 @LOT_DIV_NO = :lot_div_no
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "lot_div_no": lot_div_no,
            },
        )

        rows = result.fetchall()

        data = [
            JbMtrlItem(
                mtrlItmCd=row.MTRL_ITM_CD,
                mtrlItmSeq=row.MTRL_ITM_SEQ,
                itmNm=row.ITM_NM,
                itmSzNm=row.ITM_SZ_NM,
                ttlQty=row.TTL_QTY,
                inaudQty=row.INAUD_QTY,
                rmnQty=row.RMN_QTY,
                
                lotDivNo=row.LOT_DIV_NO,
                lotDivSeq=row.LOT_DIV_SEQ,
                ordNo=row.ORD_NO,
                ordSeq=row.ORD_SEQ,
            )
            for row in rows
        ]

        return JbMtrlListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )