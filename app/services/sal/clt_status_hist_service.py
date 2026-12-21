import re

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.sal.clt_status_hist_schema import CltStatusHistItem


class CltStatusHistService:
    """수금현황 조회. 금액, 상태 및 정렬은 DB 프로시저에서 처리한다."""

    @staticmethod
    def get_history(*, db: Session, chnl_cd: str, sl_rlse_no: str, ym: str | None = None) -> list[CltStatusHistItem]:
        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        if not chnl_cd:
            raise ValueError('로그인 채널코드를 확인할 수 없습니다.')
        sl_rlse_no = sl_rlse_no.strip() if sl_rlse_no else ""
        if not sl_rlse_no:
            raise ValueError('수주번호는 필수입니다.')
        if ym is not None and (not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", ym) or ym.startswith("0000")):
            raise ValueError("조회년월은 YYYY-MM 형식의 유효한 월이어야 합니다.")
        params = {"chnl_cd": chnl_cd, "sl_rlse_no": sl_rlse_no, "ym": ym}
        sql = text("""
            EXEC dbo.SP_SAL_CLT_STATUS_HIST
                 @CHNL_CD = :chnl_cd, @SL_RLSE_NO = :sl_rlse_no, @YM = :ym
        """)
        rows = db.execute(sql, params).mappings().all()
        return [
            CltStatusHistItem(
                rn=row.get("RN"),
                slRlseNo=row.get("SL_RLSE_NO"),
                slRlseDt=row.get("SL_RLSE_DT"),
                cltBilNo=row.get("CLT_BIL_NO"),
                areaCd=row.get("AREA_CD"),
                cltBilDt=row.get("CLT_BIL_DT"),
                coNo=row.get("CO_NO"),
                coNm=row.get("CO_NM"),
                cltCd=row.get("CLT_CD"),
                cltBilCd=row.get("CLT_BIL_CD"),
                bankAcctCd=row.get("BANK_ACCT_CD"),
                bankAcctNm=row.get("BANK_ACCT_NM"),
                cltUsrNm=row.get("CLT_USR_NM"),
                mstCltAmt=row.get("MST_CLT_AMT"),
                cltDcRt=row.get("CLT_DC_RT"),
                mstCltDcAmt=row.get("MST_CLT_DC_AMT"),
                mstSettleAmt=row.get("MST_SETTLE_AMT"),
                lossFlg=row.get("LOSS_FLG"),
                cltBilSeq=row.get("CLT_BIL_SEQ"),
                cltAmt=row.get("CLT_AMT"),
                cltDcAmt=row.get("CLT_DC_AMT"),
                settleAmt=row.get("SETTLE_AMT"),
                cltRmk=row.get("CLT_RMK"),
                bilRmk=row.get("BIL_RMK"),
                creUsrId=row.get("CRE_USR_ID"),
                creDt=row.get("CRE_DT"),
                updUsrId=row.get("UPD_USR_ID"),
                updDt=row.get("UPD_DT"),
            )
            for row in rows
        ]
