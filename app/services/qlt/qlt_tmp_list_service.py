from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.qlt.qlt_tmp_list_schema import (
    QltTmpListItem,
    QltTmpListResponse,
)


class QltTmpListService:
    """
    수입검사 목록 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        area_cd: str,
        fm_dt: date,
        to_dt: date,
        co_cd: str | None = None,
        insp_flg: str | None = None,
    ) -> QltTmpListResponse:
        """
        조회기간과 사업장(AREA_CD) 기준으로 수입검사 대상 목록을 조회한다.
        거래처코드(CO_CD), 판정(INSP_FLG)은 선택값이며 미입력 시 전체 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        area_cd = area_cd.strip() if area_cd else ""
        co_cd = co_cd.strip() if co_cd and co_cd.strip() else None
        insp_flg = insp_flg.strip() if insp_flg and insp_flg.strip() else None

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not area_cd:
            raise ValueError("사업장코드는 필수입니다.")

        if fm_dt is None:
            raise ValueError("조회 시작일은 필수입니다.")

        if to_dt is None:
            raise ValueError("조회 종료일은 필수입니다.")

        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_QLT_TMP_LIST
                 @CHNL_CD = :chnl_cd,
                 @AREA_CD = :area_cd,
                 @FM_DT    = :fm_dt,
                 @TO_DT    = :to_dt,
                 @CO_CD    = :co_cd,
                 @INSP_FLG = :insp_flg
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "area_cd": area_cd,
                "fm_dt": fm_dt.isoformat(),
                "to_dt": to_dt.isoformat(),
                "co_cd": co_cd,
                "insp_flg": insp_flg,
            },
        )

        rows = result.mappings().all()

        data = [
            QltTmpListItem(
                inaudTmpNo=row.get("INAUD_TMP_NO"),
                inaudTmpSeq=row.get("INAUD_TMP_SEQ"),
                chnlCd=row.get("CHNL_CD"),
                coCd=row.get("CO_CD"),
                coNm=row.get("CO_NM"),
                inaudDt=row.get("INAUD_DT"),
                purOrdNo=row.get("PUR_ORD_NO"),
                purOrdSeq=row.get("PUR_ORD_SEQ"),
                purOrdNm=row.get("PUR_ORD_NM"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                mtrlNmNm=row.get("MTRL_NM_NM"),
                uomNm=row.get("UOM_NM"),
                itmQty=row.get("ITM_QTY"),
                szInspFlg=row.get("SZ_INSP_FLG"),
                paintThck=row.get("PAINT_THCK"),
                inspDt=row.get("INSP_DT"),
                gbn=row.get("GBN"),
                itmRmk=row.get("ITM_RMK"),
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
                mtrlMakeDt=row.get("MTRL_MAKE_DT"),
                inspFlg=row.get("INSP_FLG"),
                slRlseNo=row.get("SL_RLSE_NO"),
                slCoCd=row.get("SL_CO_CD"),
                slCoNm=row.get("SL_CO_NM"),
                inspCd=row.get("INSP_CD"),
                inspNm=row.get("INSP_NM"),
                lotNo=row.get("LOT_NO"),
                badQty=row.get("BAD_QTY"),
                gdQty=row.get("GD_QTY"),
                inspQty=row.get("INSP_QTY"),
            )
            for row in rows
        ]

        return QltTmpListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
