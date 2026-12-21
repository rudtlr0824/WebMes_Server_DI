from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_stk_mon_clz_schema import (
    InaudStkMonClzRequest,
    InaudStkMonClzResponse,
)


class InaudStkMonClzService:
    """
    월재고 마감처리 서비스
    """

    @staticmethod
    def close(
        *,
        db: Session,
        chnl_cd: str,
        req: InaudStkMonClzRequest,
    ) -> InaudStkMonClzResponse:
        """
        기존 월재고 마감 프로시저를 호출하여 선택한 년월을 마감처리한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_STK_MON_CLZ
                 @CHNL_CD = :chnl_cd,
                 @FM_DT   = :fm_dt
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "fm_dt": req.fmDt,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError("월재고 마감처리 결과를 확인할 수 없습니다.")

            db.commit()

            return InaudStkMonClzResponse(
                rValue=row.get("R_VALUE"),
                fmDt=row.get("FM_DT"),
                chnlCd=row.get("CHNL_CD"),
            )

        except Exception:
            db.rollback()
            raise
