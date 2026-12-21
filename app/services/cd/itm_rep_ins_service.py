from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.itm_rep_ins_schema import (
    ItmRepInsertRequest,
    ItmRepInsertResponse,
)


class ItmRepInsertService:

    @staticmethod
    def insert_item_rep(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: ItmRepInsertRequest,
    ) -> ItmRepInsertResponse:

        sql = text("""
            EXEC dbo.SP_CD_ITM_REP_INSERT
                 @CHNL_CD = :chnl_cd,
                 @CAR_TP_CD = :car_tp_cd,
                 @CAR_TP_NM = :car_tp_nm,
                 @CAR_TP_SUB_NM = :car_tp_sub_nm,
                 @CO_CD = :co_cd,
                 @DELT_FLG = :delt_flg,
                 @LOGIN_USR_ID = :login_usr_id
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "car_tp_cd": payload.carTpCd,
                "car_tp_nm": payload.carTpNm,
                "car_tp_sub_nm": payload.carTpSubNm,
                "co_cd": payload.coCd,
                "delt_flg": payload.deltFlg,
                "login_usr_id": login_usr_id,
            },
        )

        row = result.fetchone()
        db.commit()

        return ItmRepInsertResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )