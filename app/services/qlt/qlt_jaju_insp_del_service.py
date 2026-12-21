from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.qlt.qlt_jaju_insp_del_schema import (
    QltJajuInspDelRequest,
    QltJajuInspDelResponse,
)


class QltJajuInspDelService:

    @staticmethod
    def delete_qlt_jaju_insp(
        *,
        db: Session,
        chnl_cd: str,
        req: QltJajuInspDelRequest,
    ) -> QltJajuInspDelResponse:

        sql = text("""
            EXEC dbo.SP_QLT_JAJU_INSP_DELETE
                 @ITM_CD      = :itm_cd,
                 @INSP_SEQ    = :insp_seq,
                 @CHNL_CD     = :chnl_cd,
                 @CUST_ITM_CD = :cust_itm_cd,
                 @INSP_TP_CD  = :insp_tp_cd
        """)

        row = db.execute(
            sql,
            {
                "itm_cd": req.itmCd,
                "insp_seq": req.inspSeq,
                "chnl_cd": chnl_cd,
                "cust_itm_cd": req.custItmCd,
                "insp_tp_cd": req.inspTpCd,
            },
        ).mappings().first()

        db.commit()

        return QltJajuInspDelResponse(
            rtnCd=row.get("RTN_CD", "OK") if row else "OK",
            rtnMsg=row.get("RTN_MSG", "삭제되었습니다.") if row else "삭제되었습니다.",
            rowCount=row.get("ROW_COUNT", 0) if row else 0,
        )