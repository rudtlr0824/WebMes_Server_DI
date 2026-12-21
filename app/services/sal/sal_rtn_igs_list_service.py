from sqlalchemy import text
from sqlalchemy.orm import Session
from app.schemas.sal.sal_rtn_igs_list_schema import SalRtnIgsListItem


class SalRtnIgsListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, **filters) -> list[SalRtnIgsListItem]:
        params = {"chnl_cd": chnl_cd, **filters}
        rows = db.execute(text('EXEC dbo.SP_SAL_RTN_IGS_LIST @CHNL_CD = :chnl_cd, @FM_DT = :fm_dt, @TO_DT = :to_dt, @CO_NO = :co_no, @AREA_CD = :area_cd'), params).mappings().all()
        return [SalRtnIgsListItem(**{
            "rn": row.get("RN"),
            "insrlNo": row.get("INSRL_NO"),
            "insrlSeq": row.get("INSRL_SEQ"),
            "inaudDt": row.get("INAUD_DT"),
            "areaCd": row.get("AREA_CD"),
            "coNo": row.get("CO_NO"),
            "coNm": row.get("CO_NM"),
            "slRlseNo": row.get("SL_RLSE_NO"),
            "slRlseSeq": row.get("SL_RLSE_SEQ"),
            "itmCd": row.get("ITM_CD"),
            "itmNm": row.get("ITM_NM"),
            "itmSzNm": row.get("ITM_SZ_NM"),
            "outQty": row.get("OUT_QTY"),
            "outPrc": row.get("OUT_PRC"),
            "outAmt": row.get("OUT_AMT"),
            "outLocCd": row.get("OUT_LOC_CD"),
            "lotNo": row.get("LOT_NO"),
            "rtnQty": row.get("RTN_QTY"),
            "waitQty": row.get("WAIT_QTY"),
            "aprvQty": row.get("APRV_QTY"),
            "rtnAvailQty": row.get("RTN_AVAIL_QTY"),
        }) for row in rows]
