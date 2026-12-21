from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_tmp_dtl_list_schema import (
    InaudTmpDtlListItem,
    InaudTmpDtlListResponse,
)


class InaudTmpDtlListService:
    """
    발주 가입고 품목 상세 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        co_no: str,
        fm_dt: date,
        to_dt: date,
    ) -> InaudTmpDtlListResponse:
        """
        선택 거래처와 조회기간의 가입고 가능한 발주 품목을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        co_no = co_no.strip() if co_no else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not co_no:
            raise ValueError("거래처코드는 필수입니다.")

        if fm_dt is None:
            raise ValueError("조회 시작일은 필수입니다.")

        if to_dt is None:
            raise ValueError("조회 종료일은 필수입니다.")

        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_TMP_DTL_LIST
                 @CHNL_CD = :chnl_cd,
                 @CO_NO   = :co_no,
                 @FM_DT   = :fm_dt,
                 @TO_DT   = :to_dt
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "co_no": co_no,
                "fm_dt": fm_dt.isoformat(),
                "to_dt": to_dt.isoformat(),
            },
        )

        rows = result.mappings().all()

        data = [
            InaudTmpDtlListItem(
                rn=row.get("RN"),
                chnlCd=row.get("CHNL_CD"),
                purDt=row.get("PUR_DT"),
                purOrdNm=row.get("PUR_ORD_NM"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                uomNm=row.get("UOM_NM"),
                inspFlg=row.get("INSP_FLG"),
                purQty=row.get("PUR_QTY"),
                purRmnQty=row.get("PUR_RMN_QTY"),
                purInQty=row.get("PUR_IN_QTY"),
                coUtPrc=row.get("CO_UT_PRC"),
                purAmt=row.get("PUR_AMT"),
                purItmRmk=row.get("PUR_ITM_RMK"),
                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                mtrlNmNm=row.get("MTRL_NM_NM"),
                coCd=row.get("CO_CD"),
                actInspFlg=row.get("ACT_INSP_FLG"),
                purOrdNo=row.get("PUR_ORD_NO"),
                purOrdSeq=row.get("PUR_ORD_SEQ"),
            )
            for row in rows
        ]

        return InaudTmpDtlListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
