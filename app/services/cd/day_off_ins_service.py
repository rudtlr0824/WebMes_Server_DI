from sqlalchemy.orm import Session
from sqlalchemy import text


class DayOffInsertService:

    @staticmethod
    def insert_day_off(
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload
    ):

        sql = text("""
            EXEC dbo.SP_CD_DAY_OFF_INSERT
                @CHNL_CD = :chnl_cd,
                @EXPT_DT = :expt_dt,
                @EXPT_RMK = :expt_rmk,
                @CRE_USR_ID = :cre_usr_id,
                @UPD_USR_ID = :upd_usr_id
        """)

        db.execute(sql, {
            "chnl_cd": chnl_cd,
            "expt_dt": payload.expt_dt,
            "expt_rmk": payload.expt_rmk,
            "cre_usr_id": login_usr_id,
            "upd_usr_id": login_usr_id
        })

        db.commit()

        return {
            "message": "휴무일이 정상적으로 등록되었습니다."
        }