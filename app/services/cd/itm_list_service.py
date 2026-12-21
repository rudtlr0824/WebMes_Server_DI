import base64
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.itm_list_schema import ItmListResponse


def to_base64(value):
    # varbinary(MAX) 컬럼은 그대로 str로 내려주면 오류가 날 수 있어서 base64로 변환
    if value is None:
        return None

    try:
        return base64.b64encode(value).decode("utf-8")
    except Exception:
        return None


class ItmListService:

    @staticmethod
    def get_item_list(
        *,
        db: Session,
        chnl_cd: str,
        itm_grp_clss_cd: str | None = None,
    ) -> list[ItmListResponse]:

        sql = text("""
            EXEC dbo.SP_CD_ITM_LIST
                 @CHNL_CD = :chnl_cd,
                 @ITM_GRP_CLSS_CD = :itm_grp_clss_cd
        """)

        rows = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "itm_grp_clss_cd": itm_grp_clss_cd,
            },
        ).fetchall()

        return [
            ItmListResponse(
                chnlCd=row.CHNL_CD,
                itmCd=row.ITM_CD,
                itmNm=row.ITM_NM,
                carItmNm=row.CAR_ITM_NM,
                carTpNm=row.CAR_TP_NM,
                prodLocCd=row.PROD_LOC_CD,
                prodLocNm=row.PROD_LOC_NM,
                itmGrpClssCd=row.ITM_GRP_CLSS_CD,
                itmGrpClssNm=row.ITM_GRP_CLSS_NM,
                n1stItmGrpCd=row.N1ST_ITM_GRP_CD,
                n1stItmGrpNm=row.N1ST_ITM_GRP_NM,
                n2ndItmGrpCd=row.N2ND_ITM_GRP_CD,
                n2ndItmGrpNm=row.N2ND_ITM_GRP_NM,
                itmSzNm=row.ITM_SZ_NM,
                itmLocCd=row.ITM_LOC_CD,
                itmLocNm=row.ITM_LOC_NM,
                subItmCd=row.SUB_ITM_CD,
                sumItmNm=row.SUM_ITM_NM,
                uomCd=row.UOM_CD,
                uomNm=row.UOM_NM,
                itmOrdCd=row.ITM_ORD_CD,
                itmOrdNm=row.ITM_ORD_NM,
                uomWgt=row.UOM_WGT,
                sfstkQty=row.SFSTK_QTY,
                ldTmVal=row.LD_TM_VAL,
                lotVal=row.LOT_VAL,
                stoTmVal=row.STO_TM_VAL,
                tactTmVal=row.TACT_TM_VAL,
                cycTmVal=row.CYC_TM_VAL,
                creDt=row.CRE_DT,
                moqQty=row.MOQ_QTY,
                abcCd=row.ABC_CD,
                abcNm=row.ABC_NM,
                actInspCd=row.ACT_INSP_CD,
                actInspNm=row.ACT_INSP_NM,
                qltyInspCd=row.QLTY_INSP_CD,
                qltyInspNm=row.QLTY_INSP_NM,
                itmDesc=row.ITM_DESC,
                actInspFlg=row.ACT_INSP_FLG,
                deltFlg=row.DELT_FLG,

                # 아래는 나중에 사용할 수 있는 컬럼
                itmPlsteNo=row.ITM_PLSTE_NO,
                itmPlsteFileNm=row.ITM_PLSTE_FILE_NM,
                itmPlsteFile=to_base64(row.ITM_PLSTE_FILE),
                itmStdFile=to_base64(row.ITM_STD_FILE),
                itmStdFileNm=row.ITM_STD_FILE_NM,
                mtrlNmCd=row.MTRL_NM_CD,
                bodLenVal=row.BOD_LEN_VAL,
                scrwLenCd=row.SCRW_LEN_CD,
                mdPerQty=str(row.MD_PER_QTY) if row.MD_PER_QTY is not None else None,
                pkPerQty=str(row.PK_PER_QTY) if row.PK_PER_QTY is not None else None,
                maxTorVal=row.MAX_TOR_VAL,
                minTorVal=row.MIN_TOR_VAL,
                inspItmGrpCd=row.INSP_ITM_GRP_CD,
                inspItmGrpNm=row.INSP_ITM_GRP_NM,
                uomRunWgt=row.UOM_RUN_WGT,
                prodRgstDt=row.PROD_RGST_DT,
                hdLenCd=row.HD_LEN_CD,
                scrwBodLenVal=row.SCRW_BOD_LEN_VAL,
                skinHdlCd=row.SKIN_HDL_CD,
                itmLen=row.ITM_LEN,
            )
            for row in rows
        ]