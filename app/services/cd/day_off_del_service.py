from sqlalchemy.orm import Session
from sqlalchemy import text


class DayOffDeleteService:

    @staticmethod
    def delete_day_off(
        db: Session,
        chnl_cd: str,
        payload
    ):

        sql = text("""
            EXEC dbo.SP_CD_DAY_OFF_DELETE
                @CHNL_CD = :chnl_cd,
                @EXPT_DT = :expt_dt
        """)

        db.execute(sql, {
            "chnl_cd": chnl_cd,
            "expt_dt": payload.expt_dt
        })

        db.commit()

        return {
            "message": "휴무일이 정상적으로 삭제되었습니다."
        }