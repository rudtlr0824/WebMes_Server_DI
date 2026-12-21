import base64
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from app.schemas.cd.itm_upd_schema import (
    ItmUpdRequest,
    ItmUpdResponse,
)


def empty_to_none(value):
    # Swagger에서 ""로 들어온 값은 DB에는 NULL로 넣기 위한 처리
    if value == "":
        return None
    return value


def decode_base64(value):
    # 파일 base64 문자열을 DB varbinary(MAX)에 넣기 위한 처리
    # None이면 프로시저에서 기존 파일 유지
    if not value:
        return None

    try:
        return base64.b64decode(value)
    except Exception:
        return None


class ItmUpdService:

    @staticmethod
    def update_item(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: ItmUpdRequest,
    ) -> ItmUpdResponse:

        sql = text("""
            EXEC dbo.SP_CD_ITM_UPDATE
                 @CHNL_CD           = :chnl_cd,
                 @ITM_CD            = :itm_cd,
                 @ITM_NM            = :itm_nm,
                 @CAR_ITM_NM        = :car_itm_nm,
                 @PROD_LOC_CD       = :prod_loc_cd,
                 @ITM_GRP_CLSS_CD   = :itm_grp_clss_cd,
                 @N1ST_ITM_GRP_CD   = :n1st_itm_grp_cd,
                 @N2ND_ITM_GRP_CD   = :n2nd_itm_grp_cd,
                 @ITM_SZ_NM         = :itm_sz_nm,
                 @ITM_LOC_CD        = :itm_loc_cd,
                 @SUB_ITM_CD        = :sub_itm_cd,
                 @UOM_CD            = :uom_cd,
                 @ITM_ORD_CD        = :itm_ord_cd,
                 @UOM_WGT           = :uom_wgt,
                 @SFSTK_QTY         = :sfstk_qty,
                 @LD_TM_VAL         = :ld_tm_val,
                 @LOT_VAL           = :lot_val,
                 @STO_TM_VAL        = :sto_tm_val,
                 @TACT_TM_VAL       = :tact_tm_val,
                 @CYC_TM_VAL        = :cyc_tm_val,
                 @MOQ_QTY           = :moq_qty,
                 @ABC_CD            = :abc_cd,
                 @ACT_INSP_CD       = :act_insp_cd,
                 @QLTY_INSP_CD      = :qlty_insp_cd,
                 @ITM_DESC          = :itm_desc,
                 @ACT_INSP_FLG      = :act_insp_flg,
                 @DELT_FLG          = :delt_flg,
                 @ITM_PLSTE_NO      = :itm_plste_no,
                 @ITM_PLSTE_FILE_NM = :itm_plste_file_nm,
                 @ITM_PLSTE_FILE    = :itm_plste_file,
                 @ITM_STD_FILE      = :itm_std_file,
                 @ITM_STD_FILE_NM   = :itm_std_file_nm,
                 @MTRL_NM_CD        = :mtrl_nm_cd,
                 @BOD_LEN_VAL       = :bod_len_val,
                 @SCRW_LEN_CD       = :scrw_len_cd,
                 @MD_PER_QTY        = :md_per_qty,
                 @PK_PER_QTY        = :pk_per_qty,
                 @MAX_TOR_VAL       = :max_tor_val,
                 @MIN_TOR_VAL       = :min_tor_val,
                 @INSP_ITM_GRP_CD   = :insp_itm_grp_cd,
                 @UOM_RUN_WGT       = :uom_run_wgt,
                 @PROD_RGST_DT      = :prod_rgst_dt,
                 @HD_LEN_CD         = :hd_len_cd,
                 @SCRW_BOD_LEN_VAL  = :scrw_bod_len_val,
                 @SKIN_HDL_CD       = :skin_hdl_cd,
                 @ITM_LEN           = :itm_len,
                 @LOGIN_USR_ID      = :login_usr_id
        """)

        params = {
            "chnl_cd": chnl_cd,
            "itm_cd": payload.itmCd,
            "itm_nm": empty_to_none(payload.itmNm),
            "car_itm_nm": empty_to_none(payload.carItmNm),
            "prod_loc_cd": empty_to_none(payload.prodLocCd),
            "itm_grp_clss_cd": empty_to_none(payload.itmGrpClssCd),
            "n1st_itm_grp_cd": empty_to_none(payload.n1stItmGrpCd),
            "n2nd_itm_grp_cd": empty_to_none(payload.n2ndItmGrpCd),
            "itm_sz_nm": empty_to_none(payload.itmSzNm),
            "itm_loc_cd": empty_to_none(payload.itmLocCd),
            "sub_itm_cd": empty_to_none(payload.subItmCd),
            "uom_cd": empty_to_none(payload.uomCd),
            "itm_ord_cd": empty_to_none(payload.itmOrdCd),
            "uom_wgt": payload.uomWgt,
            "sfstk_qty": payload.sfstkQty,
            "ld_tm_val": payload.ldTmVal,
            "lot_val": payload.lotVal,
            "sto_tm_val": payload.stoTmVal,
            "tact_tm_val": payload.tactTmVal,
            "cyc_tm_val": payload.cycTmVal,
            "moq_qty": payload.moqQty,
            "abc_cd": empty_to_none(payload.abcCd),
            "act_insp_cd": empty_to_none(payload.actInspCd),
            "qlty_insp_cd": empty_to_none(payload.qltyInspCd),
            "itm_desc": empty_to_none(payload.itmDesc),
            "act_insp_flg": empty_to_none(payload.actInspFlg),
            "delt_flg": empty_to_none(payload.deltFlg),
            "itm_plste_no": empty_to_none(payload.itmPlsteNo),
            "itm_plste_file_nm": empty_to_none(payload.itmPlsteFileNm),
            "itm_plste_file": decode_base64(payload.itmPlsteFile),
            "itm_std_file": decode_base64(payload.itmStdFile),
            "itm_std_file_nm": empty_to_none(payload.itmStdFileNm),
            "mtrl_nm_cd": empty_to_none(payload.mtrlNmCd),
            "bod_len_val": payload.bodLenVal,
            "scrw_len_cd": empty_to_none(payload.scrwLenCd),
            "md_per_qty": empty_to_none(payload.mdPerQty),
            "pk_per_qty": empty_to_none(payload.pkPerQty),
            "max_tor_val": payload.maxTorVal,
            "min_tor_val": payload.minTorVal,
            "insp_itm_grp_cd": empty_to_none(payload.inspItmGrpCd),
            "uom_run_wgt": payload.uomRunWgt,
            "prod_rgst_dt": payload.prodRgstDt,
            "hd_len_cd": empty_to_none(payload.hdLenCd),
            "scrw_bod_len_val": payload.scrwBodLenVal,
            "skin_hdl_cd": empty_to_none(payload.skinHdlCd),
            "itm_len": payload.itmLen,
            "login_usr_id": login_usr_id,
        }

        try:
            db.execute(sql, params)
            db.commit()

            return ItmUpdResponse(
                rtnCd="OK",
                rtnMsg="품목 수정 성공"
            )

        except DBAPIError as e:
            db.rollback()
            return ItmUpdResponse(
                rtnCd="ERR",
                rtnMsg=f"DB 오류: {str(e.orig)}"
            )

        except Exception as e:
            db.rollback()
            return ItmUpdResponse(
                rtnCd="ERR",
                rtnMsg=f"서버 오류: {str(e)}"
            )