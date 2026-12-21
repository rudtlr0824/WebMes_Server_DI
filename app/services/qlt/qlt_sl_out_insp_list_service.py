from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.qlt.qlt_sl_out_insp_list_schema import (
    QltSlOutInspListItem,
    QltSlOutInspListResponse,
)


class QltSlOutInspListService:
    """
    출하검사(출하 상세) 목록 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
    ) -> QltSlOutInspListResponse:
        """
        출하일자 기준으로 출하검사 목록을 조회한다.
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
            EXEC dbo.SP_QLT_SL_OUT_INSP_LIST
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
            QltSlOutInspListItem(
                slRlseDt=row.get("SL_RLSE_DT"),
                slRlseNo=row.get("SL_RLSE_NO"),
                slRlseSeq=row.get("SL_RLSE_SEQ"),
                rlseCmdNo=row.get("RLSE_CMD_NO"),
                slCoCd=row.get("SL_CO_CD"),
                coNm=row.get("CO_NM"),
                slItmCd=row.get("SL_ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                uomCd=row.get("UOM_CD"),
                uomNm=row.get("UOM_NM"),
                slItmQty=row.get("SL_ITM_QTY"),
                badQty=row.get("BAD_QTY"),
                inspNo=row.get("INSP_NO"),
                mtrlMakeDt=row.get("MTRL_MAKE_DT"),
                mtrlExpDy=row.get("MTRL_EXP_DY"),
                lotNo=row.get("LOT_NO"),
                inspDt=row.get("INSP_DT"),
                inspFlg=row.get("INSP_FLG"),
                gbn=row.get("GBN"),
                okFlg=row.get("OK_FLG"),
                slItmRmk=row.get("SL_ITM_RMK"),
            )
            for row in rows
        ]

        return QltSlOutInspListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
