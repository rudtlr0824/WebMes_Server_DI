from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.qlt.qlt_jaju_card_chart_schema import (
    QltJajuCardChartItem,
    QltJajuCardChartResponse,
)


class QltJajuCardChartService:
    """
    자주검사현황 카드/도넛 차트 조회 서비스
    """

    @staticmethod
    def get_chart(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
    ) -> QltJajuCardChartResponse:
        """
        조회기간 기준으로 자주검사 요약 건수와 완료율을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if fm_dt is None:
            raise ValueError("조회 시작일은 필수입니다.")

        if to_dt is None:
            raise ValueError("조회 종료일은 필수입니다.")

        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_QLT_JAJU_CARD_CHART
                 @CHNL_CD = :chnl_cd,
                 @FM_DT   = :fm_dt,
                 @TO_DT   = :to_dt
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt.isoformat(),
                "to_dt": to_dt.isoformat(),
            },
        )

        row = result.mappings().first()

        if row is None:
            return QltJajuCardChartResponse(
                rtnCd="OK",
                rtnMsg="조회 완료",
                data=QltJajuCardChartItem(),
            )

        data = QltJajuCardChartItem(
            ttlCnt=row.get("TTL_CNT") or 0,
            cmplCnt=row.get("CMPL_CNT") or 0,
            ingCnt=row.get("ING_CNT") or 0,
            uninspCnt=row.get("UNINSP_CNT") or 0,
            ngCnt=row.get("NG_CNT") or 0,
            okCnt=row.get("OK_CNT") or 0,
            okRate=row.get("OK_RATE") or 0,
        )

        return QltJajuCardChartResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
