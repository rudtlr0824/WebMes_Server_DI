from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_tmp_hist_schema import (
    InaudTmpHistItem,
    InaudTmpHistResponse,
)


class InaudTmpHistService:
    """
    발주 가입고 내역 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
        co_cd: str | None = None,
    ) -> InaudTmpHistResponse:
        """
        조회기간과 거래처를 기준으로 등록된 발주 가입고 내역을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""

        if co_cd is not None:
            co_cd = co_cd.strip()

            if co_cd == "" or co_cd.lower() in ("null", "none", "undefined"):
                co_cd = None

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if fm_dt is None:
            raise ValueError("조회 시작일은 필수입니다.")

        if to_dt is None:
            raise ValueError("조회 종료일은 필수입니다.")

        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_TMP_HIST
                 @CHNL_CD = :chnl_cd,
                 @FM_DT   = :fm_dt,
                 @TO_DT   = :to_dt,
                 @CO_CD   = :co_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt.isoformat(),
                "to_dt": to_dt.isoformat(),
                "co_cd": co_cd,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudTmpHistItem(
                rn=row.get("RN"),
                inaudDt=row.get("INAUD_DT"),
                inaudTmpNm=row.get("INAUD_TMP_NM"),
                coNm=row.get("CO_NM"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                uomNm=row.get("UOM_NM"),
                purQty=row.get("PUR_QTY"),
                itmQty=row.get("ITM_QTY"),
                rmnItmQty=row.get("RMN_ITM_QTY"),
                impItmPrc=row.get("IMP_ITM_PRC"),
                impItmAmt=row.get("IMP_ITM_AMT"),
                locNm=row.get("LOC_NM"),
                purOrdNm=row.get("PUR_ORD_NM"),
                itmRmk=row.get("ITM_RMK"),
                inspQty=row.get("INSP_QTY"),
                badQty=row.get("BAD_QTY"),
                okFlg=row.get("OK_FLG"),
                inspFlg=row.get("INSP_FLG"),
                inFlg=row.get("IN_FLG"),
                coCd=row.get("CO_CD"),
                locCd=row.get("LOC_CD"),
                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                mtrlNmNm=row.get("MTRL_NM_NM"),
                mtrlNmCd=row.get("MTRL_NM_CD"),
                itmWgt=row.get("ITM_WGT"),
                uomCd=row.get("UOM_CD"),
                creUsrId=row.get("CRE_USR_ID"),
                creUsrNm=row.get("CRE_USR_NM"),
                creDt=row.get("CRE_DT"),
                itmLocNm=row.get("ITM_LOC_NM"),
                inspNo=row.get("INSP_NO"),
                coMakeNo=row.get("CO_MAKE_NO"),
                mtrlMakeDt=row.get("MTRL_MAKE_DT"),
                mtrlExpDy=row.get("MTRL_EXP_DY"),
                batchCd=row.get("BATCH_CD"),
                areaCd=row.get("AREA_CD"),
                areaNm=row.get("AREA_NM"),
                purOrdNo=row.get("PUR_ORD_NO"),
                purOrdSeq=row.get("PUR_ORD_SEQ"),
                inaudTmpNo=row.get("INAUD_TMP_NO"),
                inaudTmpSeq=row.get("INAUD_TMP_SEQ"),
            )
            for row in rows
        ]

        return InaudTmpHistResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
