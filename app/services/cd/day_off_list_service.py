from sqlalchemy.orm import Session
from sqlalchemy import text


class DayOffListService:

    @staticmethod
    def get_day_off_list(
        db: Session,
        chnl_cd: str
    ):

        sql = text("""
            EXEC dbo.SP_CD_DAY_OFF_LIST
                @CHNL_CD = :chnl_cd
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd
        })

        rows = result.fetchall()

        return {
            "items": [
                {
                    "chnl_cd": row.CHNL_CD,
                    "expt_dt": row.EXPT_DT,
                    "expt_rmk": row.EXPT_RMK,
                    "upd_usr_id": row.UPD_USR_ID
                }
                for row in rows
            ]
        }