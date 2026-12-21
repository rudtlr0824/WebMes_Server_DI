from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_igs_dtl_list_schema import (
    InaudIgsDtlListItem,
    InaudIgsDtlListResponse,
)


class InaudIgsDtlListService:
    """
    판매등록 품목 목록 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        sl_rlse_no: str,
        rout_cd: str,
    ) -> InaudIgsDtlListResponse:
        """
        수주번호와 공정코드를 기준으로 판매등록 대상 품목을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        sl_rlse_no = sl_rlse_no.strip() if sl_rlse_no else ""
        rout_cd = rout_cd.strip() if rout_cd else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not sl_rlse_no:
            raise ValueError("수주번호는 필수입니다.")

        if not rout_cd:
            raise ValueError("공정코드는 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_IGS_DTL_LIST
                 @CHNL_CD    = :chnl_cd,
                 @SL_RLSE_NO = :sl_rlse_no,
                 @ROUT_CD    = :rout_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "sl_rlse_no": sl_rlse_no,
                "rout_cd": rout_cd,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudIgsDtlListItem(
                slRlseNo=row.get("SL_RLSE_NO"),
                slRlseSeq=row.get("SL_RLSE_SEQ"),
                slRlseNm=row.get("SL_RLSE_NM"),
                slItmCd=row.get("SL_ITM_CD"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                itmGrpClssNm=row.get("ITM_GRP_CLSS_NM"),
                n1stItmGrpNm=row.get("N1ST_ITM_GRP_NM"),
                mtrlNmNm=row.get("MTRL_NM_NM"),
                uomNm=row.get("UOM_NM"),
                slItmQty=row.get("SL_ITM_QTY"),
                itmQty=row.get("ITM_QTY"),
                rmnQty=row.get("RMN_QTY"),
                slItmPrcVal=row.get("SL_ITM_PRC_VAL"),
                slItmPrcDcRt=row.get("SL_ITM_PRC_DC_RT"),
                itmPrc=row.get("ITM_PRC"),
                slRtnItmTaxAmt=row.get("SL_RTN_ITM_TAX_AMT"),
                itmAmt=row.get("ITM_AMT"),
                slItmRmk=row.get("SL_ITM_RMK"),
                chnlCd=row.get("CHNL_CD"),
                prodNoFlg=row.get("PROD_NO_FLG"),
                prodGdQty=row.get("PROD_GD_QTY"),
            )
            for row in rows
        ]

        return InaudIgsDtlListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
