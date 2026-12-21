from sqlalchemy.orm import Session
from sqlalchemy import text
import json
from datetime import datetime

from app.schemas.man.inaud_save_schema import (
    InaudSaveRequest,
    InaudSaveResponse,
)


class InaudSaveService:

    @staticmethod
    def save(
        *,
        db: Session,
        chnl_cd: str,
        req: InaudSaveRequest,
        usr_id: str,
    ) -> InaudSaveResponse:

        sql = text("""
            EXEC dbo.SP_INAUD_SAVE
                 @CHNL_CD      = :chnl_cd,
                 @AREA_CD      = :area_cd,
                 @INAUD_DT     = :inaud_dt,
                 @RQST_EMPE_ID = :rqst_empe_id,
                 @CO_NO        = :co_no,
                 @ORD_TP_CD    = :ord_tp_cd,
                 @CRE_USR_ID   = :usr_id,
                 @INAUD_ORG_NO = :inaud_org_no,
                 @LOT_NO       = :lot_no,
                 @INSERT_JSON  = :insert_json,
                 @UPDATE_JSON  = :update_json,
                 @DELETE_JSON  = :delete_json
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "area_cd": req.areaCd,
                "inaud_dt": datetime.fromisoformat(req.inaudDt),  # 🔥 datetime 변환
                "rqst_empe_id": req.rqstEmpeId,
                "co_no": req.coNo,
                "ord_tp_cd": req.ordTpCd,
                "usr_id": usr_id,
                "inaud_org_no": req.inaudOrgNo,
                "lot_no": req.lotNo,

                "insert_json": json.dumps([x.model_dump(mode="json") for x in req.insertList]),
                "update_json": json.dumps([x.model_dump(mode="json") for x in req.updateList]),
                "delete_json": json.dumps([x.model_dump(mode="json") for x in req.deleteList]),
            },
        )

        row = result.fetchone()

        db.commit()

        if row is None:
            return InaudSaveResponse(rtnCd="FAIL", rtnMsg="결과 없음")

        return InaudSaveResponse(
            rtnCd=row.rtnCd,
            rtnMsg=row.rtnMsg,
        )