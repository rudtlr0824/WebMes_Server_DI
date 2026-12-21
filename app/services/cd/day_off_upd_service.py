from sqlalchemy.orm import Session
from sqlalchemy import text


class DayOffUpdateService:

    @staticmethod
    def update_day_off(
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload
    ):

        sql = text("""
            EXEC dbo.SP_CD_DAY_OFF_UPDATE
                @CHNL_CD = :chnl_cd,
                @EXPT_DT = :expt_dt,
                @EXPT_RMK = :expt_rmk,
                @UPD_USR_ID = :upd_usr_id
        """)

        db.execute(sql, {
            "chnl_cd": chnl_cd,
            "expt_dt": payload.expt_dt,
            "expt_rmk": payload.expt_rmk,
            "upd_usr_id": login_usr_id
        })

        db.commit()

        return {
            "message": "휴무일이 정상적으로 수정되었습니다."
        }