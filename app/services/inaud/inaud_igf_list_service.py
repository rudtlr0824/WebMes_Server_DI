from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_igf_list_schema import (
    InaudIgfListItem,
    InaudIgfListResponse,
)


class InaudIgfListService:
    """
    작업지시별 생산불출 내역 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        lot_div_no: str,
    ) -> InaudIgfListResponse:
        """
        작업지시번호에 해당하는 생산불출 내역을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        lot_div_no = lot_div_no.strip() if lot_div_no else ""

        if not chnl_cd:
            raise ValueError(
                "로그인 채널코드를 확인할 수 없습니다."
            )

        if not lot_div_no:
            raise ValueError(
                "작업지시번호는 필수입니다."
            )

        sql = text("""
            EXEC dbo.SP_INAUD_IGF_LIST
                 @CHNL_CD    = :chnl_cd,
                 @LOT_DIV_NO = :lot_div_no
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "lot_div_no": lot_div_no,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudIgfListItem(
                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),
                inaudCd=row.get("INAUD_CD"),
                inaudNm=row.get("INAUD_NM"),
                locCd=row.get("LOC_CD"),
                locNm=row.get("LOC_NM"),
                coNo=row.get("CO_NO"),
                coNm=row.get("CO_NM"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                outQty=row.get("OUT_QTY"),
                itmWgt=row.get("ITM_WGT"),
                ordNo=row.get("ORD_NO"),
                ordSeq=row.get("ORD_SEQ"),
                purItmRmk=row.get("PUR_ITM_RMK"),
                inaudPrc=row.get("INAUD_PRC"),
                inaudAmt=row.get("INAUD_AMT"),
                clzFlg=row.get("CLZ_FLG"),
                itmLocNm=row.get("ITM_LOC_NM"),
                rn=row.get("RN"),
                mdQty=row.get("MD_QTY"),
                inaudDt=row.get("INAUD_DT"),
                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                mtrlNmNm=row.get("MTRL_NM_NM"),
            )
            for row in rows
        ]

        return InaudIgfListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
