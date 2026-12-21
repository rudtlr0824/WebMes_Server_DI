from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.qlt.qlt_etc_insp_list_schema import (
    QltEtcInspListItem,
    QltEtcInspListResponse,
)


class QltEtcInspListService:
    """
    기타작업검사 목록 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
        insp_flg: str | None = None,
    ) -> QltEtcInspListResponse:
        """
        조회기간(생성일자) 기준으로 기타지시 LOT 분할 건의 검사 대상 목록을 조회한다.
        판정(INSP_FLG)은 선택값이며 미입력 시 전체 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        insp_flg = insp_flg.strip() if insp_flg and insp_flg.strip() else None

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if fm_dt is None:
            raise ValueError("조회 시작일은 필수입니다.")

        if to_dt is None:
            raise ValueError("조회 종료일은 필수입니다.")

        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_QLT_ETC_INSP_LIST
                 @CHNL_CD  = :chnl_cd,
                 @FM_DT    = :fm_dt,
                 @TO_DT    = :to_dt,
                 @INSP_FLG = :insp_flg
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt.isoformat(),
                "to_dt": to_dt.isoformat(),
                "insp_flg": insp_flg,
            },
        )

        rows = result.mappings().all()

        data = [
            QltEtcInspListItem(
                lotDivNo=row.get("LOT_DIV_NO"),
                lotDivSeq=row.get("LOT_DIV_SEQ"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                inspDt=row.get("INSP_DT"),
                mtrlMakeDt=row.get("MTRL_MAKE_DT"),
                uomNm=row.get("UOM_NM"),
                lotDivQty=row.get("LOT_DIV_QTY"),
                prodGdQty=row.get("PROD_GD_QTY"),
                gdQty=row.get("GD_QTY"),
                badQty=row.get("BAD_QTY"),
                prssInspFlg=row.get("PRSS_INSP_FLG"),
                inspFlg=row.get("INSP_FLG"),
                gbn=row.get("GBN"),
                lotNo=row.get("LOT_NO"),
                inspDesc=row.get("INSP_DESC"),
                szCd=row.get("SZ_CD"),
                szCd2=row.get("SZ_CD_2"),
                szCd3=row.get("SZ_CD_3"),
                szCd4=row.get("SZ_CD_4"),
                szCd5=row.get("SZ_CD_5"),
                szVal=row.get("SZ_VAL"),
                szVal2=row.get("SZ_VAL_2"),
                szVal3=row.get("SZ_VAL_3"),
                szVal4=row.get("SZ_VAL_4"),
                szVal5=row.get("SZ_VAL_5"),
            )
            for row in rows
        ]

        return QltEtcInspListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
