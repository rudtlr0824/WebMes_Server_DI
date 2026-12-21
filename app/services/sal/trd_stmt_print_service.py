import json
from datetime import date, datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.sal.trd_stmt_print_schema import RlseCmdPrintItem, RlseCmdPrintReq


class RlseCmdPrintService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, payload: RlseCmdPrintReq) -> list[RlseCmdPrintItem]:
        if not chnl_cd or not chnl_cd.strip():
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")
        selected_json = None if payload.selectedRows is None else json.dumps(
            [row.model_dump(mode="json") for row in payload.selectedRows], ensure_ascii=False,
        )
        sql = text("""
            EXEC dbo.SP_SAL_RLSE_CMD_PRINT
                 @CHNL_CD = :chnl_cd, @FM_DT = :fm_dt, @TO_DT = :to_dt,
                 @AREA_CD = :area_cd, @CO_NO = :co_no, @SELECT_JSON = :select_json
        """)
        rows = db.execute(sql, {
            "chnl_cd": chnl_cd.strip(), "fm_dt": payload.fmDt.isoformat(),
            "to_dt": payload.toDt.isoformat(), "area_cd": payload.areaCd,
            "co_no": payload.coNo, "select_json": selected_json,
        }).mappings().all()

        def date_text(value):
            if isinstance(value, datetime):
                return value.isoformat(sep=" ")
            if isinstance(value, date):
                return value.isoformat()
            return value

        return [RlseCmdPrintItem(
            rn=row.get("RN"),
            alsNo=row.get("ALS_NO"),
            rlseCmdNo=row.get("RLSE_CMD_NO"),
            rlseCmdSeq=row.get("RLSE_CMD_SEQ"),
            slRlseNm=row.get("SL_RLSE_NM"),
            slRlseNo=row.get("SL_RLSE_NO"),
            slRlseSeq=row.get("SL_RLSE_SEQ"),
            slRlseDt=date_text(row.get("SL_RLSE_DT")),
            slDueDt=date_text(row.get("SL_DUE_DT")),
            knt=row.get("KNT"),
            creDt=date_text(row.get("CRE_DT")),
            slCoCd=row.get("SL_CO_CD"),
            coNm=row.get("CO_NM"),
            coNo=row.get("CO_NO"),
            hdqtrPstNo=row.get("HDQTR_PST_NO"),
            hdqtrAddr=row.get("HDQTR_ADDR"),
            hdqtrPhnNo=row.get("HDQTR_PHN_NO"),
            itmCd=row.get("ITM_CD"),
            itmNm=row.get("ITM_NM"),
            itmSzNm=row.get("ITM_SZ_NM"),
            uomNm=row.get("UOM_NM"),
            slItmQty=row.get("SL_ITM_QTY"),
            itmQty=row.get("ITM_QTY"),
            rmnQty=row.get("RMN_QTY"),
            slItmPrcVal=row.get("SL_ITM_PRC_VAL"),
            itmPrc=row.get("ITM_PRC"),
            slRtnItmTaxAmt=row.get("SL_RTN_ITM_TAX_AMT"),
            itmAmt=row.get("ITM_AMT"),
            itmRmk=row.get("ITM_RMK"),
            chnlCd=row.get("CHNL_CD"),
        ) for row in rows]
