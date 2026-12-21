from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inuad_dtl_list_schema import (
    InaudDtlListItem,
    InaudDtlListResponse,
)


class InaudDtlListService:
    """
    품목입출고 상세 목록 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        insrl_no: str,
    ) -> InaudDtlListResponse:
        """
        수불번호에 해당하는 품목입출고 상세 목록을 조회한다.

        chnl_cd:
            로그인 사용자의 채널코드

        insrl_no:
            조회할 수불번호
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        insrl_no = insrl_no.strip() if insrl_no else ""

        if not chnl_cd:
            raise ValueError(
                "로그인 채널코드를 확인할 수 없습니다."
            )

        if not insrl_no:
            raise ValueError(
                "수불번호는 필수입니다."
            )

        sql = text("""
            EXEC dbo.SP_INAUD_DTL_LIST
                 @CHNL_CD  = :chnl_cd,
                 @INSRL_NO = :insrl_no
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "insrl_no": insrl_no,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudDtlListItem(
                chnlCd=row.get("CHNL_CD"),
                rn=row.get("RN"),

                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),

                inaudCd=row.get("INAUD_CD"),
                inaudNm=row.get("INAUD_NM"),

                locCd=row.get("LOC_CD"),
                locNm=row.get("LOC_NM"),

                inaudDt=row.get("INAUD_DT"),

                coNo=row.get("CO_NO"),
                coNm=row.get("CO_NM"),

                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                mtrlNmNm=row.get("MTRL_NM_NM"),

                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),

                uomCd=row.get("UOM_CD"),
                uomNm=row.get("UOM_NM"),

                inaudQty=row.get("INAUD_QTY"),
                inaudPrc=row.get("INAUD_PRC"),
                inaudAmt=row.get("INAUD_AMT"),

                itmWgt=row.get("ITM_WGT"),

                ordNo=row.get("ORD_NO"),
                ordSeq=row.get("ORD_SEQ"),

                clzFlg=row.get("CLZ_FLG"),
                itmLocNm=row.get("ITM_LOC_NM"),

                mdQty=row.get("MD_QTY"),

                lotNo=row.get("LOT_NO"),
                inaudRmk=row.get("INAUD_RMK"),
            )
            for row in rows
        ]

        return InaudDtlListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )