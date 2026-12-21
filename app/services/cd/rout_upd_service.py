from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.rout_upd_schema import (
    RoutUpdateRequest,
    RoutUpdateResponse,
)


class RoutUpdateService:

    @staticmethod
    def update_rout(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: RoutUpdateRequest,
    ) -> RoutUpdateResponse:

        sql = text("""
            EXEC dbo.SP_CD_ROUT_UPDATE
                 @ROUT_ORD_SEQ = :rout_ord_seq,
                 @ROUT_CD = :rout_cd,
                 @ROUT_NM = :rout_nm,
                 @LOC_CD = :loc_cd,
                 @ROUT_RMK = :rout_rmk,
                 @DELT_FLG = :delt_flg,
                 @LOGIN_USR_ID = :login_usr_id,
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(sql, {
            "rout_ord_seq": payload.routOrdSeq,
            "rout_cd": payload.routCd,
            "rout_nm": payload.routNm,
            "loc_cd": payload.locCd,
            "rout_rmk": payload.routRmk,
            "delt_flg": payload.deltFlg,
            "login_usr_id": login_usr_id,
            "chnl_cd": chnl_cd,
        })

        row = result.fetchone()
        db.commit()

        return RoutUpdateResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )