from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.qlt.qlt_jaju_ins_schema import (
    QltJajuInsRequest,
    QltJajuInsResponse,
)


class QltJajuInsService:

    @staticmethod
    def insert_qlt_jaju(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: QltJajuInsRequest,
    ) -> QltJajuInsResponse:

        sql = text("""
            EXEC dbo.SP_QLT_JAJU_INSERT
                 @CHNL_CD     = :chnl_cd,
                 @ITM_CD      = :itm_cd,
                 @GBN         = :gbn,
                 @INSP_DT     = :insp_dt,
                 @CRE_USR_ID  = :cre_usr_id,
                 @UPD_USR_ID  = :upd_usr_id,
                 @CUST_ITM_CD = :cust_itm_cd
        """)

        row = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "itm_cd": req.itmCd,
                "gbn": req.gbn,
                "insp_dt": req.inspDt.strftime("%Y-%m-%d"),
                "cre_usr_id": usr_id,
                "upd_usr_id": usr_id,
                "cust_itm_cd": req.custItmCd,
            },
        ).mappings().first()

        db.commit()

        return QltJajuInsResponse(
            rtnCd=row.get("RTN_CD", "OK") if row else "OK",
            rtnMsg=row.get("RTN_MSG", "저장되었습니다.") if row else "저장되었습니다.",
            rowCount=row.get("ROW_COUNT", 0) if row else 0,
        )