from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.qlt.qlt_out_insp_list_schema import (
    QltOutInspListItem,
    QltOutInspListResponse,
)


class QltOutInspListService:
    """
    출하검사 목록 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
    ) -> QltOutInspListResponse:
        """
        조회기간 기준으로 출하검사 대상 목록을 조회한다.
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
            EXEC dbo.SP_QLT_OUT_INSP_LIST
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

        rows = result.mappings().all()

        data = [
            QltOutInspListItem(
                slRlseNo=row.get("SL_RLSE_NO"),
                coNm=row.get("CO_NM"),
                lotDivNo=row.get("LOT_DIV_NO"),
                lotDivSeq=row.get("LOT_DIV_SEQ"),
                lotDivRmk=row.get("LOT_DIV_RMK"),
                slItmCd=row.get("SL_ITM_CD"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                mtrlNmNm=row.get("MTRL_NM_NM"),
                inspDt=row.get("INSP_DT"),
                mtrlMakeDt=row.get("MTRL_MAKE_DT"),
                uomNm=row.get("UOM_NM"),
                slItmQty=row.get("SL_ITM_QTY"),
                lotDivQty=row.get("LOT_DIV_QTY"),
                prodGdQty=row.get("PROD_GD_QTY"),
                gdQty=row.get("GD_QTY"),
                badQty=row.get("BAD_QTY"),
                prssInspFlg=row.get("PRSS_INSP_FLG"),
                inspFlg=row.get("INSP_FLG"),
                gbn=row.get("GBN"),
                lotNo=row.get("LOT_NO"),
                inspDesc=row.get("INSP_DESC"),
            )
            for row in rows
        ]

        return QltOutInspListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
