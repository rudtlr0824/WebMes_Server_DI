from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi

from app.core.exception_handlers import register_exception_handlers
from database import Base, engine
from config import CORS_ORIGINS

# ─────────────────────────────
# 라우터 import
# ─────────────────────────────
from app.routers.auth.auth_router import router as auth_router

# ────────────────────────────────시스템───────────────────────────────────────────────────────
# 시스템 관리 - 공지사항
from app.routers.sys.notice_router import router as notice_router
from app.routers.sys.notice_dtl_router import router as notice_dtl_router
from app.routers.sys.notice_upd_router import router as notice_upd_router
from app.routers.sys.notice_del_router import router as notice_del_router
from app.routers.sys.notice_ins_router import router as notice_ins_router
# 시스템 관리 - 개발요청사항
from app.routers.sys.rqst_router import router as rqst_router
from app.routers.sys.rqst_dtl_router import router as rqst_dtl_router
from app.routers.sys.rqst_upd_router import router as rqst_upd_router
from app.routers.sys.rqst_ins_router import router as rqst_ins_router
from app.routers.sys.rqst_ans_upd_router import router as rqst_ans_upd_router
# 시스템 관리 - 로그인현황
from app.routers.sys.lgin_list_router import router as lgin_list_router

# 시스템 관리 - 사용자관리
from app.routers.sys.usr_list_router import router as usr_list_router
from app.routers.sys.usr_ins_router import router as usr_ins_router
from app.routers.sys.usr_upd_router import router as usr_upd_router
from app.routers.sys.usr_dtl_router import router as usr_dtl_router
from app.routers.sys.usr_grp_ins_router import router as usr_grp_ins_router
from app.routers.sys.usr_grp_upd_router import router as usr_grp_upd_router
from app.routers.sys.usr_grp_del_router import router as usr_grp_del_router


# 시스템 관리 - 사용자 메뉴권한 관리

from app.routers.sys.sys_usr_pgm_router import router as sys_usr_pgm_router
from app.routers.sys.sys_usr_pgm_ins_router import router as sys_usr_pgm_ins_router
from app.routers.sys.sys_usr_pgm_upd_router import router as sys_usr_pgm_upd_router
from app.routers.sys.sys_usr_pgm_del_router import router as sys_usr_pgm_del_router
# 시스템 관리 - 시스템분류코드
from app.routers.sys.sys_cd_router import router as sys_cd_router
from app.routers.sys.sys_cd_dtl_router import router as sys_cd_dtl_router
from app.routers.sys.sys_cd_ins_router import router as sys_cd_ins_router
from app.routers.sys.sys_cd_dtl_ins_router import router as sys_cd_dtl_ins_router
from app.routers.sys.sys_cd_upd_router import router as sys_cd_upd_router
from app.routers.sys.sys_cd_dtl_upd_router import router as sys_cd_dtl_upd_router

# ─────────────────────────────기초──────────────────────────────────────────────────────────
# 기초코드 관리 - 품목마스터
from app.routers.cd.itm_list_router import router as itm_list_router
from app.routers.cd.itm_dtl_router import router as itm_dtl_router
from app.routers.cd.itm_ins_router import router as itm_ins_router
from app.routers.cd.itm_upd_router import router as itm_upd_router
from app.routers.cd.cd_itm_img_router import router as cd_itm_img_router
from app.routers.cd.cd_itm_img_ins_router import router as cd_itm_img_ins_router
from app.routers.cd.cd_itm_img_upd_router import router as cd_itm_img_upd_router
from app.routers.cd.cd_itm_img_del_router import router as cd_itm_img_del_router

# 기초코드 관리 - 품목그룹관리
from app.routers.cd.itm_grp_list_router import router as itm_grp_list_router
from app.routers.cd.itm_grp_dtl_list_router import router as itm_grp_dtl_list_router
from app.routers.cd.itm_grp_ins_router import router as itm_grp_ins_router
from app.routers.cd.itm_grp_upd_router import router as itm_grp_upd_router
# 기초코드 관리 - 품목군관리
from app.routers.cd.itm_rep_list_router import router as itm_rep_list_router
from app.routers.cd.itm_rep_ins_router import router as itm_rep_ins_router
from app.routers.cd.itm_rep_upd_router import router as itm_rep_upd_router
from app.routers.cd.itm_rep_del_router import router as itm_rep_del_router
# 기초코드 관리 - 공정코드관리
from app.routers.cd.rout_list_router import router as rout_list_router
from app.routers.cd.rout_ins_router import router as rout_ins_router
from app.routers.cd.rout_upd_router import router as rout_upd_router
from app.routers.cd.rout_del_router import router as rout_del_router
# 기초코드 관리 - 설비코드관리
from app.routers.cd.eq_list_router import router as eq_list_router
from app.routers.cd.eq_ins_router import router as eq_ins_router
from app.routers.cd.eq_upd_router import router as eq_upd_router
from app.routers.cd.eq_del_router import router as eq_del_router
# 기초코드 관리 - 금형코드관리
from app.routers.cd.mold_list_router import router as mold_list_router
from app.routers.cd.mold_ins_router import router as mold_ins_router
from app.routers.cd.mold_upd_router import router as mold_upd_router
from app.routers.cd.mold_del_router import router as mold_del_router
# 기초코드 관리 - 설비금형연계
from app.routers.cd.eq_mold_list_router import router as eq_mold_list_router
from app.routers.cd.eq_mold_ins_router import router as eq_mold_ins_router
from app.routers.cd.eq_mold_del_router import router as eq_mold_del_router

# 기초코드 관리 - 제품마스터관리
from app.routers.cd.mtrl_itm_list_router import router as mtrl_itm_list_router
from app.routers.cd.itm_rout_list_router import router as itm_rout_list_router
from app.routers.cd.mtrl_itm_ins_router import router as mtrl_itm_ins_router
from app.routers.cd.mtrl_itm_upd_router import router as mtrl_itm_upd_router
from app.routers.cd.mtrl_itm_del_router import router as mtrl_itm_del_router
from app.routers.cd.itm_rout_ins_router import router as itm_rout_ins_router
from app.routers.cd.itm_rout_del_router import router as itm_rout_del_router
from app.routers.cd.itm_rout_upd_router import router as itm_rout_upd_router
from app.routers.cd.itm_rout_seq_upd_router import router as itm_rout_seq_upd_router

# 기초코드 관리 - BOM등록 관리
from app.routers.cd.bom_list_router import router as bom_list_router
from app.routers.cd.bom_dtl_list_router import router as bom_dtl_list_router
from app.routers.cd.bom_ins_router import router as bom_ins_router
from app.routers.cd.bom_upd_router import router as bom_upd_router
from app.routers.cd.bom_del_router import router as bom_del_router

# 기초코드 관리 - 정전개/역전개
from app.routers.cd.jjg_dan_list_router import router as jjg_dan_list_router
from app.routers.cd.jjg_da_list_router import router as jjg_da_list_router
from app.routers.cd.yjg_dan_list_router import router as yjg_dan_list_router
from app.routers.cd.yjg_da_list_router import router as yjg_da_list_router

# 기초코드 관리 - 거래처관리
from app.routers.cd.co_list_router import router as co_list_router
from app.routers.cd.co_ins_router import router as co_ins_router
from app.routers.cd.co_upd_router import router as co_upd_router

# 기초코드 관리 - 휴무일관리
from app.routers.cd.day_off_list_router import router as day_off_list_router
from app.routers.cd.day_off_ins_router import router as day_off_ins_router
from app.routers.cd.day_off_upd_router import router as day_off_upd_router
from app.routers.cd.day_off_del_router import router as day_off_del_router

# ─────────────────────────────영업──────────────────────────────────────────────────────────

# 영업 관리 - 수주등록
from app.routers.sal.sl_mst_list_router import router as sl_mst_list_router
from app.routers.sal.sl_mst_ins_router import router as sl_mst_ins_router
from app.routers.sal.sl_mst_upd_router import router as sl_mst_upd_router
from app.routers.sal.sl_mst_del_router import router as sl_mst_del_router
from app.routers.sal.sl_dtl_list_router import router as sl_dtl_list_router
from app.routers.sal.sl_dtl_ins_router import router as sl_dtl_ins_router
from app.routers.sal.sl_dtl_upd_router import router as sl_dtl_upd_router
from app.routers.sal.sl_dtl_del_router import router as sl_dtl_del_router

# 영업 관리 - 수주현황
from app.routers.sal.sl_result_list_router import router as sl_result_list_router

# 영업 관리 - 거래명세서 발행 목록
from app.routers.sal.trd_stmt_router import router as trd_stmt_router
from app.routers.sal.trd_stmt_print_router import router as trd_stmt_print_router
from app.routers.sal.clt_bil_mst_router import router as clt_bil_mst_router
from app.routers.sal.clt_bil_ins_router import router as clt_bil_ins_router
from app.routers.sal.clt_bil_upd_router import router as clt_bil_upd_router
from app.routers.sal.clt_bil_list_router import router as clt_bil_list_router
from app.routers.sal.clt_bil_dtl_router import router as clt_bil_dtl_router
from app.routers.sal.clt_bil_del_router import router as clt_bil_del_router

# 영업 관리 - 수금현황
from app.routers.sal.clt_status_list_router import router as clt_status_list_router
from app.routers.sal.clt_status_co_mon_list_router import router as clt_status_co_mon_list_router
from app.routers.sal.clt_status_sum_router import router as clt_status_sum_router
from app.routers.sal.clt_status_hist_router import router as clt_status_hist_router

# 영업관리 - 반품등록관리
from app.routers.sal.sal_rtn_igs_list_router import router as sal_rtn_igs_list_router
from app.routers.sal.sal_rtn_reg_list_router import router as sal_rtn_reg_list_router
from app.routers.sal.sal_rtn_mst_list_router import router as sal_rtn_mst_list_router
from app.routers.sal.sal_rtn_dtl_list_router import router as sal_rtn_dtl_list_router
from app.routers.sal.sal_rtn_ins_router import router as sal_rtn_ins_router
from app.routers.sal.sal_rtn_upd_router import router as sal_rtn_upd_router
from app.routers.sal.sal_rtn_del_router import router as sal_rtn_del_router

# 영업관리 - 반품승인관리
from app.routers.sal.sal_rtn_aprv_list_router import router as sal_rtn_aprv_list_router
from app.routers.sal.sal_rtn_aprv_router import router as sal_rtn_aprv_router
from app.routers.sal.sal_rtn_aprv_cancel_router import router as sal_rtn_aprv_cancel_router

# 영업 관리 - 반품현황
from app.routers.sal.sal_rtn_status_list_router import router as sal_rtn_status_list_router
from app.routers.sal.rt_result_list_router import router as rt_result_list_router

# ─────────────────────────────생산──────────────────────────────────────────────────────────

# 생산 관리 - 실적등록
from app.routers.man.jb_rout_list_router import router as jb_rout_list_router
from app.routers.man.jb_list_router import router as jb_list_router
from app.routers.man.jb_ins_router import router as jb_ins_router
from app.routers.man.jb_upd_router import router as jb_upd_router
from app.routers.man.jb_del_router import router as jb_del_router
from app.routers.man.jb_hist_router import router as jb_hist_router

# 생산 관리 - 투입자재
from app.routers.man.inaud_save_router import router as inaud_save_router
from app.routers.man import jb_mtrl_list_router
from app.routers.man import jb_mtrl_his_router


# 생산 관리 - 계획생산 작업지시
from app.routers.man.prod_pln_list_router import router as prod_pln_list_router
from app.routers.man.prod_pln_ins_router import router as prod_pln_ins_router
from app.routers.man.prod_pln_upd_router import router as prod_pln_upd_router
from app.routers.man.prod_pln_del_router import router as prod_pln_del_router

# 생산 관리 - 주문생산 작업지시
from app.routers.man.prod_order_mst_list_router import router as prod_order_mst_list_router
from app.routers.man.prod_order_dtl_list_router import router as prod_order_dtl_list_router
from app.routers.man.prod_order_dtl_ins_router import router as prod_order_dtl_ins_router
from app.routers.man.prod_order_dtl_upd_router import router as prod_order_dtl_upd_router
from app.routers.man.prod_order_dtl_del_router import router as prod_order_dtl_del_router
from app.routers.man.per_prod_list_router import router as per_prod_list_router
from app.routers.man.per_regi_list_router import router as per_regi_list_router

# 생산 관리 - 품목도면관리
from app.routers.dwg.dwg_itm_mst_list_router import router as dwg_itm_mst_list_router
from app.routers.dwg.dwg_itm_dwg_dtl_list_router import router as dwg_itm_dwg_dtl_list_router
from app.routers.dwg.dwg_itm_dwg_dtl_ins_router import router as dwg_itm_dwg_dtl_ins_router
from app.routers.dwg.dwg_itm_dwg_dtl_upd_router import router as dwg_itm_dwg_dtl_upd_router
from app.routers.dwg.dwg_itm_dwg_dtl_del_router import router as dwg_itm_dwg_dtl_del_router
from app.routers.dwg.dwg_itm_sop_list_router import router as dwg_itm_sop_list_router
from app.routers.dwg.dwg_itm_sop_ins_router import router as dwg_itm_sop_ins_router
from app.routers.dwg.dwg_itm_sop_upd_router import router as dwg_itm_sop_upd_router
from app.routers.dwg.dwg_itm_sop_del_router import router as dwg_itm_sop_del_router
from app.routers.dwg.dwg_mold_dwg_list_router import router as dwg_mold_dwg_list_router
from app.routers.dwg.dwg_mold_dwg_ins_router import router as dwg_mold_dwg_ins_router
from app.routers.dwg.dwg_mold_dwg_upd_router import router as dwg_mold_dwg_upd_router
from app.routers.dwg.dwg_mold_dwg_del_router import router as dwg_mold_dwg_del_router
from app.routers.dwg.dwg_eq_dwg_list_router import router as dwg_eq_dwg_list_router
from app.routers.dwg.dwg_eq_dwg_ins_router import router as dwg_eq_dwg_ins_router
from app.routers.dwg.dwg_eq_dwg_upd_router import router as dwg_eq_dwg_upd_router
from app.routers.dwg.dwg_eq_dwg_del_router import router as dwg_eq_dwg_del_router

# 생산 관리 - 실적등록
from app.routers.man.prod_bad_list_router import router as prod_bad_list_router
from app.routers.man.prod_bad_ins_router import router as prod_bad_ins_router
from app.routers.man.prod_bad_upd_router import router as prod_bad_upd_router
from app.routers.man.prod_bad_del_router import router as prod_bad_del_router
from app.routers.man.prod_idle_list_router import router as prod_idle_list_router
from app.routers.man.prod_idle_ins_router import router as prod_idle_ins_router
from app.routers.man.prod_idle_upd_router import router as prod_idle_upd_router
from app.routers.man.prod_idle_del_router import router as prod_idle_del_router
from app.routers.man.prod_mold_list_router import router as prod_mold_list_router
from app.routers.man.prod_mold_ins_router import router as prod_mold_ins_router
from app.routers.man.prod_mold_upd_router import router as prod_mold_upd_router
from app.routers.man.prod_mold_del_router import router as prod_mold_del_router

# 생산관리 - 실적 현황
from app.routers.man.prod_result_list_router import router as prod_result_list_router

# ────────────────────────────품질───────────────────────────────────────────────────────────

# 품질 관리 - 자주검사
from app.routers.qlt import qlt_jaju_his_router
from app.routers.qlt import qlt_jaju_work_list_router
from app.routers.qlt import qlt_jaju_dtl_router
from app.routers.qlt import qlt_jaju_ins_router
from app.routers.qlt import qlt_jaju_upd_router



# 품질 관리 - 자주검사항목관리
from app.routers.qlt import qlt_jaju_insp_cd_router
from app.routers.qlt import qlt_jaju_insp_ins_router
from app.routers.qlt import qlt_jaju_insp_upd_router
from app.routers.qlt import qlt_jaju_insp_del_router
from app.routers.qlt import qlt_jaju_img_list_router
from app.routers.qlt import qlt_jaju_img_ins_router
from app.routers.qlt import qlt_jaju_img_upd_router
from app.routers.qlt import qlt_jaju_img_del_router


# 품질 관리 - 자주검사현황
from app.routers.qlt import qlt_jaju_card_chart_router
from app.routers.qlt import qlt_jaju_bar_chart_router


# 품질 관리 - 수입검사
from app.routers.qlt import qlt_tmp_list_router
from app.routers.qlt import qlt_tmp_upd_router
from app.routers.qlt import qlt_tmp_bad_list_router
from app.routers.qlt import qlt_tmp_bad_ins_router
from app.routers.qlt import qlt_tmp_bad_upd_router
from app.routers.qlt import qlt_tmp_bad_del_router


# 품질 관리 - 출하검사
from app.routers.qlt import qlt_out_insp_list_router
from app.routers.qlt import qlt_sl_out_insp_list_router
from app.routers.qlt import qlt_sl_out_insp_upd_router

# 품질 관리 - 계획생산작업검사
from app.routers.qlt import qlt_etc_insp_list_router
from app.routers.qlt import qlt_etc_insp_upd_router

# ───────────────────────────────구매────────────────────────────────────────────────────────
# 구매 관리 - 발주서등록
from app.routers.pur.pur_ord_mst_list_router import router as pur_ord_mst_router
from app.routers.pur.pur_ord_dtl_list_router import router as pur_ord_dtl_router
from app.routers.pur.pur_ord_mst_sub_router import router as pur_ord_mst_sub_router
from app.routers.pur.pur_ord_co_mtrl_list_router import router as pur_ord_co_mtrl_router
from app.routers.pur.pur_ord_mtrl_list_router import router as pur_ord_mtrl_router
from app.routers.pur.pur_ord_mst_ins_router import router as pur_ord_mst_ins_router
from app.routers.pur.pur_ord_mst_upd_router import router as pur_ord_mst_upd_router
from app.routers.pur.pur_ord_mst_del_router import router as pur_ord_mst_del_router
from app.routers.pur.pur_ord_dtl_ins_router import router as pur_ord_dtl_ins_router
from app.routers.pur.pur_ord_dtl_upd_router import router as pur_ord_dtl_upd_router
from app.routers.pur.pur_ord_dtl_del_router import router as pur_ord_dtl_del_router
# 구매 관리 - 발주현황
from app.routers.pur.pur_ord_result_list_router import router as pur_ord_result_list_router
# 구매 관리 - 소요량계산
from app.routers.pur.mtrl_calc_mst_list_router import router as mtrl_calc_mst_list_router
from app.routers.pur.mtrl_calc_dtl_list_router import router as mtrl_calc_dtl_list_router
from app.routers.pur.mtrl_mrp_calc_router import router as mtrl_mrp_calc_router
# 구매 관리 - 매입단가관리
from app.routers.pur.pur_prc_mtrl_mst_list_router import router as pur_prc_mtrl_mst_list_router
from app.routers.pur.pur_prc_mtrl_dtl_list_router import router as pur_prc_mtrl_dtl_list_router
from app.routers.pur.pur_prc_mtrl_dtl_ins_router import router as pur_prc_mtrl_dtl_ins_router
from app.routers.pur.pur_prc_mtrl_dtl_upd_router import router as pur_prc_mtrl_dtl_upd_router
from app.routers.pur.pur_prc_mtrl_dtl_del_router import router as pur_prc_mtrl_dtl_del_router
# 구매 관리 - 매입정산마감
from app.routers.pur.pur_cal_clz_mst_list_router import router as pur_cal_clz_mst_list_router
from app.routers.pur.pur_cal_clz_dtl_list_router import router as pur_cal_clz_dtl_list_router
# 구매 관리 - 거래처별매입현황
from app.routers.pur.pur_co_status_list_router import router as pur_co_status_list_router
from app.routers.pur.pur_cal_clz_close_router import router as pur_cal_clz_close_router
from app.routers.pur.pur_clz_close_cancel_router import router as pur_clz_close_cancel_router

# 구매 관리 - MRP발주서등록
from app.routers.pur.pur_mrp_ord_mst_list_router import router as pur_mrp_ord_mst_list_router
# ───────────────────────────────자재────────────────────────────────────────────────────────

#자재 관리 - 품목 기타입고/기타출고
from app.routers.inaud import inuad_mast_list_router
from app.routers.inaud import inuad_mast_ins_router
from app.routers.inaud import inuad_mast_upd_router
from app.routers.inaud import inuad_mast_del_router
from app.routers.inaud import inuad_dtl_list_router
from app.routers.inaud import inuad_dtl_ins_router
from app.routers.inaud import inuad_dtl_upd_router
from app.routers.inaud import inuad_dtl_del_router

#자재 관리 - 생산불출
from app.routers.inaud import inaud_igf_list_router
from app.routers.inaud import inaud_mrp_list_router
from app.routers.inaud import inaud_igf_ins_router
from app.routers.inaud import inaud_igf_upd_router
from app.routers.inaud import inaud_igf_del_router
from app.routers.inaud import inaud_igs_mst_list_router
from app.routers.inaud import inaud_igs_dtl_list_router
from app.routers.inaud import inaud_igs_ins_router
from app.routers.inaud import inaud_igs_del_router
from app.routers.inaud import inaud_igs_hist_router
from app.routers.inaud import inaud_in_hist_router
from app.routers.inaud import inaud_out_hist_router
from app.routers.inaud import inaud_tmp_mst_list_router
from app.routers.inaud import inaud_tmp_dtl_list_router
from app.routers.inaud import inaud_tmp_ins_router
from app.routers.inaud import inaud_tmp_del_router
from app.routers.inaud import inaud_tmp_hist_router
from app.routers.inaud import inaud_rgu_mst_list_router
from app.routers.inaud import inaud_rgu_dtl_list_router
from app.routers.inaud import inaud_rgu_hist_router
from app.routers.inaud import inaud_rgu_ins_router
from app.routers.inaud import inaud_rgu_del_router

#자재 관리 - 현재고현황
from app.routers.inaud import inaud_stk_list_router
from app.routers.inaud import inaud_stk_dtl_list_router
from app.routers.inaud import inaud_stk_loc_list_router

#자재 관리 - 월재고마감
from app.routers.inaud import inaud_mon_clz_list_router
from app.routers.inaud import inaud_stk_mon_clz_router

#자재 관리 - LOT 정추적
from app.routers.inaud import inaud_lot_pre_trck_router
from app.routers.inaud import inaud_lot_pre_trck_prod_list_router
from app.routers.inaud import inaud_lot_pre_trck_lot_list_router
#자재 관리 - LOT 역추적
from app.routers.inaud import inaud_lot_bck_trck_router
from app.routers.inaud import inaud_lot_bck_trck_lot_list_router
from app.routers.inaud import inaud_lot_bck_trck_use_list_router
#자재 관리 - LOT 재고
from app.routers.inaud import inaud_lot_stk_mst_router
from app.routers.inaud import inaud_lot_stk_list_router
from app.routers.inaud import inaud_lot_stk_list_dtl_router

# 자재관리 - 자재청구 의뢰등록
from app.routers.inaud.comm_itm_rqst_router import router as comm_itm_rqst_router
# 자재관리 - 자재청구 출고
from app.routers.inaud.comm_itm_out_router import router as comm_itm_out_router
# 자재관리 - 자재청구 현황 (조회 전용)
from app.routers.inaud.comm_itm_rqst_status_router import router as comm_itm_rqst_status_router

# ──────────────────────────콤보─────────────────────────────────────────────────────────────
# 콤보박스 
from app.routers.sys.sys_cd_call_router import router as sys_cd_call_router
from app.routers.cd.cd_co_call_router import router as cd_co_call_router
from app.routers.cd.cd_itm_call_router import router as cd_itm_call_router
from app.routers.cd.cd_eq_call_router import router as cd_eq_call_router
from app.routers.cd.cd_mold_call_router import router as cd_mold_call_router
from app.routers.man.man_prod_call_router import router as man_prod_call_router
# ───────────────────────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="KSTD API",
    description="ERP/MES 통합 플랫폼 API",
    version="1.0.0",
    contact={
        "name": "J Smart Solution",
        "email": "smart@jss21.com",
    },
)

register_exception_handlers(app)

# ─────────────────────────────
# CORS 설정
# ─────────────────────────────
# 브라우저에서 오는 크로스 도메인 요청(CORS)을 안전하게 허용하면서
# 쿠키(세션/JWT)도 주고받을 수 있게 설정

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────
# OPTIONS preflight fallback
# ─────────────────────────────

@app.options("/{rest_of_path:path}")
async def preflight_handler(rest_of_path: str):
    return {"status": "ok"}



# ─────────────────────────────
# 라우터 등록
# ─────────────────────────────
# 인증 / 로그인 / 토큰
app.include_router(auth_router)

# 대일전자 확장 API는 기존 로그인 세션과 회사별 별도 권한을 함께 확인한다.
from app.di.api import make_router as make_di_router
from app.core.dependencies import get_current_user as di_identity
from app.db.session import get_db as di_session
app.include_router(make_di_router(di_session, di_identity))
# ───────────────────────────────시스템────────────────────────────────────────────────────────
# 시스템 관리 - 공지사항
app.include_router(notice_router)
app.include_router(notice_dtl_router)
app.include_router(notice_upd_router)
app.include_router(notice_del_router)
app.include_router(notice_ins_router)
# 시스템 관리 - 개발요청사항
app.include_router(rqst_router)
app.include_router(rqst_dtl_router)
app.include_router(rqst_upd_router)
app.include_router(rqst_ins_router)
app.include_router(rqst_ans_upd_router)
# 시스템 관리 - 로그인현황
app.include_router(lgin_list_router)
# 시스템 관리 - 사용자관리
app.include_router(usr_list_router)
app.include_router(usr_ins_router)
app.include_router(usr_upd_router)
app.include_router(usr_dtl_router)

app.include_router(usr_grp_ins_router)
app.include_router(usr_grp_upd_router)
app.include_router(usr_grp_del_router)

# 시스템 관리 - 사용자 메뉴권한 관리
from app.routers.sys.usr_upd_router import router as usr_upd_router
app.include_router(sys_usr_pgm_router)
app.include_router(sys_usr_pgm_ins_router)
app.include_router(sys_usr_pgm_upd_router)
app.include_router(sys_usr_pgm_del_router)
# 시스템 관리 - 시스템분류코드
app.include_router(sys_cd_router)
app.include_router(sys_cd_dtl_router)
app.include_router(sys_cd_ins_router)
app.include_router(sys_cd_dtl_ins_router)
app.include_router(sys_cd_upd_router)
app.include_router(sys_cd_dtl_upd_router)

# ───────────────────────────기초────────────────────────────────────────────────────────────
# 기초코드 관리 - 품목마스터
app.include_router(itm_list_router)
app.include_router(itm_dtl_router)
app.include_router(itm_ins_router)
app.include_router(itm_upd_router)
app.include_router(cd_itm_img_router)
app.include_router(cd_itm_img_ins_router)
app.include_router(cd_itm_img_upd_router)
app.include_router(cd_itm_img_del_router)

# 기초코드 관리 - 품목그룹관리
app.include_router(itm_grp_list_router)
app.include_router(itm_grp_dtl_list_router)
app.include_router(itm_grp_ins_router)
app.include_router(itm_grp_upd_router)
# 기초코드 관리 - 품목군관리
app.include_router(itm_rep_list_router)
app.include_router(itm_rep_ins_router)
app.include_router(itm_rep_upd_router)
app.include_router(itm_rep_del_router)
# 기초코드 관리 - 공정코드관리
app.include_router(rout_list_router)
app.include_router(rout_ins_router)
app.include_router(rout_upd_router)
app.include_router(rout_del_router)
# 기초코드 관리 - 설비코드관리
app.include_router(eq_list_router)
app.include_router(eq_ins_router)
app.include_router(eq_upd_router)
app.include_router(eq_del_router)
# 기초코드 관리 - 금형코드관리
app.include_router(mold_list_router)
app.include_router(mold_ins_router)
app.include_router(mold_upd_router)
app.include_router(mold_del_router)
# 기초코드 관리 - 설비금형연계
app.include_router(eq_mold_list_router)
app.include_router(eq_mold_ins_router)
app.include_router(eq_mold_del_router)
# 기초코드 관리 - 제품마스터관리
app.include_router(mtrl_itm_list_router)
app.include_router(itm_rout_list_router)
app.include_router(mtrl_itm_ins_router)
app.include_router(mtrl_itm_upd_router)
app.include_router(mtrl_itm_del_router)
app.include_router(itm_rout_ins_router)
app.include_router(itm_rout_del_router)
app.include_router(itm_rout_upd_router)
app.include_router(itm_rout_seq_upd_router)

# 기초코드 관리 - BOM등록 관리
app.include_router(bom_list_router)
app.include_router(bom_dtl_list_router)
app.include_router(bom_ins_router)
app.include_router(bom_upd_router)
app.include_router(bom_del_router)
# 기초코드 관리 - 정전개/역전개
app.include_router(jjg_dan_list_router)
app.include_router(jjg_da_list_router)
app.include_router(yjg_dan_list_router)
app.include_router(yjg_da_list_router)
# 기초코드 관리 - 거래처관리
app.include_router(co_list_router)
app.include_router(co_ins_router)
app.include_router(co_upd_router)
# 기초코드 관리 - 휴무일관리
app.include_router(day_off_list_router)
app.include_router(day_off_ins_router)
app.include_router(day_off_upd_router)
app.include_router(day_off_del_router)
# ─────────────────────────영업──────────────────────────────────────────────────────────────
# 영업 관리 - 수주등록
app.include_router(sl_mst_list_router)
app.include_router(sl_mst_ins_router)
app.include_router(sl_mst_upd_router)
app.include_router(sl_mst_del_router)
app.include_router(sl_dtl_list_router)
app.include_router(sl_dtl_ins_router)
app.include_router(sl_dtl_upd_router)
app.include_router(sl_dtl_del_router)
# 영업 관리 - 수주현황
app.include_router(sl_result_list_router)
app.include_router(trd_stmt_router)
app.include_router(trd_stmt_print_router)
# 영업 관리 - 수금관리
app.include_router(clt_bil_mst_router)
app.include_router(clt_bil_ins_router)
app.include_router(clt_bil_upd_router)
app.include_router(clt_bil_list_router)
app.include_router(clt_bil_dtl_router)
app.include_router(clt_bil_del_router)
# 영업 관리 - 수금현황
app.include_router(clt_status_list_router)
app.include_router(clt_status_co_mon_list_router)
app.include_router(clt_status_sum_router)
app.include_router(clt_status_hist_router)


# 영업관리 - 반품등록관리
app.include_router(sal_rtn_igs_list_router, prefix="/inaud")
app.include_router(sal_rtn_reg_list_router, prefix="/inaud")
app.include_router(sal_rtn_mst_list_router, prefix="/inaud")
app.include_router(sal_rtn_dtl_list_router, prefix="/inaud")
app.include_router(sal_rtn_ins_router, prefix="/inaud")
app.include_router(sal_rtn_upd_router, prefix="/inaud")
app.include_router(sal_rtn_del_router, prefix="/inaud")


# 영업관리 - 반품승인관리
app.include_router(sal_rtn_aprv_list_router, prefix="/inaud")
app.include_router(sal_rtn_aprv_router, prefix="/inaud")
app.include_router(sal_rtn_aprv_cancel_router, prefix="/inaud")


# 영업관리 - 반품현황
app.include_router(sal_rtn_status_list_router, prefix="/inaud")
app.include_router(rt_result_list_router)

# ──────────────────────생산─────────────────────────────────────────────────────────────────

# 생산 관리 - 실적등록
app.include_router(jb_rout_list_router)
app.include_router(jb_list_router)
app.include_router(jb_ins_router)
app.include_router(jb_upd_router)
app.include_router(jb_del_router)
app.include_router(jb_hist_router)

# 생산 관리 - 투입자재
app.include_router(inaud_save_router)
app.include_router(jb_mtrl_list_router.router)
app.include_router(jb_mtrl_his_router.router)

# 생산 관리 - 계획생산 작업지시
app.include_router(prod_pln_list_router)
app.include_router(prod_pln_ins_router)
app.include_router(prod_pln_upd_router)
app.include_router(prod_pln_del_router)

# 생산 관리 - 주문생산 작업지시
app.include_router(prod_order_mst_list_router)
app.include_router(prod_order_dtl_list_router)
app.include_router(prod_order_dtl_ins_router)
app.include_router(prod_order_dtl_upd_router)
app.include_router(prod_order_dtl_del_router)
app.include_router(per_prod_list_router)
app.include_router(per_regi_list_router)
app.include_router(dwg_itm_mst_list_router)
app.include_router(dwg_itm_dwg_dtl_list_router)
app.include_router(dwg_itm_dwg_dtl_ins_router)
app.include_router(dwg_itm_dwg_dtl_upd_router)
app.include_router(dwg_itm_dwg_dtl_del_router)
app.include_router(dwg_itm_sop_list_router)
app.include_router(dwg_itm_sop_ins_router)
app.include_router(dwg_itm_sop_upd_router)
app.include_router(dwg_itm_sop_del_router)
app.include_router(dwg_mold_dwg_list_router)
app.include_router(dwg_mold_dwg_ins_router)
app.include_router(dwg_mold_dwg_upd_router)
app.include_router(dwg_mold_dwg_del_router)
app.include_router(dwg_eq_dwg_list_router)
app.include_router(dwg_eq_dwg_ins_router)
app.include_router(dwg_eq_dwg_upd_router)
app.include_router(dwg_eq_dwg_del_router)

# 생산 관리 - 실적등록
app.include_router(prod_bad_list_router)
app.include_router(prod_bad_ins_router)
app.include_router(prod_bad_upd_router)
app.include_router(prod_bad_del_router)
app.include_router(prod_idle_list_router)
app.include_router(prod_idle_ins_router)
app.include_router(prod_idle_upd_router)
app.include_router(prod_idle_del_router)
app.include_router(prod_mold_list_router)
app.include_router(prod_mold_ins_router)
app.include_router(prod_mold_upd_router)
app.include_router(prod_mold_del_router)

# 생산 관리 - 실적현황
app.include_router(prod_result_list_router)

# ─────────────────────────────품질──────────────────────────────────────────────────────────

# 품질 관리 - 자주검사
app.include_router(qlt_jaju_his_router.router)
app.include_router(qlt_jaju_work_list_router.router)
app.include_router(qlt_jaju_dtl_router.router)
app.include_router(qlt_jaju_ins_router.router)
app.include_router(qlt_jaju_upd_router.router)

# 품질 관리 - 자주검사항목관리
app.include_router(qlt_jaju_insp_cd_router.router)
app.include_router(qlt_jaju_insp_ins_router.router)
app.include_router(qlt_jaju_insp_upd_router.router)
app.include_router(qlt_jaju_insp_del_router.router)
app.include_router(qlt_jaju_img_list_router.router)
app.include_router(qlt_jaju_img_ins_router.router)
app.include_router(qlt_jaju_img_upd_router.router)
app.include_router(qlt_jaju_img_del_router.router)


# 품질 관리 - 자주검사현황
app.include_router(qlt_jaju_card_chart_router.router)
app.include_router(qlt_jaju_bar_chart_router.router)


# 품질 관리 - 수입검사
app.include_router(qlt_tmp_list_router.router)
app.include_router(qlt_tmp_upd_router.router)
app.include_router(qlt_tmp_bad_list_router.router)
app.include_router(qlt_tmp_bad_ins_router.router)
app.include_router(qlt_tmp_bad_upd_router.router)
app.include_router(qlt_tmp_bad_del_router.router)


# 품질 관리 - 출하검사
app.include_router(qlt_out_insp_list_router.router)
app.include_router(qlt_sl_out_insp_list_router.router)
app.include_router(qlt_sl_out_insp_upd_router.router)


# 품질 관리 - 계획생산작업검사
app.include_router(qlt_etc_insp_list_router.router)
app.include_router(qlt_etc_insp_upd_router.router)

# ───────────────────────구매───────────────────────────────────────────────────────────────

# 구매 관리 - 발주서등록
app.include_router(pur_ord_mst_router)
app.include_router(pur_ord_dtl_router)
app.include_router(pur_ord_mst_sub_router)
app.include_router(pur_ord_co_mtrl_router)
app.include_router(pur_ord_mtrl_router)
app.include_router(pur_ord_mst_ins_router)
app.include_router(pur_ord_mst_upd_router)
app.include_router(pur_ord_mst_del_router)
app.include_router(pur_ord_dtl_ins_router)
app.include_router(pur_ord_dtl_upd_router)
app.include_router(pur_ord_dtl_del_router)
# 구매 관리 - 발주현황
app.include_router(pur_ord_result_list_router)
# 구매 관리 - 소요량계산
app.include_router(mtrl_calc_mst_list_router)
app.include_router(mtrl_calc_dtl_list_router)
app.include_router(mtrl_mrp_calc_router)
# 구매 관리 - 매입단가관리
app.include_router(pur_prc_mtrl_mst_list_router)
app.include_router(pur_prc_mtrl_dtl_list_router)
app.include_router(pur_prc_mtrl_dtl_ins_router)
app.include_router(pur_prc_mtrl_dtl_upd_router)
app.include_router(pur_prc_mtrl_dtl_del_router)
# 구매 관리 - 매입정산마감
app.include_router(pur_cal_clz_mst_list_router)
app.include_router(pur_cal_clz_dtl_list_router)
# 구매 관리 - 거래처별매입현황
app.include_router(pur_co_status_list_router)
app.include_router(pur_cal_clz_close_router)
app.include_router(pur_clz_close_cancel_router)

# 구매 관리 - MRP발주서등록
app.include_router(pur_mrp_ord_mst_list_router)

# ───────────────────────자재────────────────────────────────────────────────────────────────

#자재 관리 - 품목 기타입고/기타출고
app.include_router(inuad_mast_list_router.router)
app.include_router(inuad_mast_ins_router.router)
app.include_router(inuad_mast_upd_router.router)
app.include_router(inuad_mast_del_router.router)
app.include_router(inuad_dtl_list_router.router)
app.include_router(inuad_dtl_ins_router.router)
app.include_router(inuad_dtl_upd_router.router)
app.include_router(inuad_dtl_del_router.router)

#자재 관리 - 생산불출
app.include_router(inaud_igf_list_router.router)
app.include_router(inaud_mrp_list_router.router)
app.include_router(inaud_igf_ins_router.router)
app.include_router(inaud_igf_upd_router.router)
app.include_router(inaud_igf_del_router.router)
app.include_router(inaud_igs_mst_list_router.router)
app.include_router(inaud_igs_dtl_list_router.router)
app.include_router(inaud_igs_ins_router.router)
app.include_router(inaud_igs_del_router.router)
app.include_router(inaud_igs_hist_router.router)
app.include_router(inaud_in_hist_router.router)
app.include_router(inaud_out_hist_router.router)
app.include_router(inaud_tmp_mst_list_router.router)
app.include_router(inaud_tmp_dtl_list_router.router)
app.include_router(inaud_tmp_ins_router.router)
app.include_router(inaud_tmp_del_router.router)
app.include_router(inaud_tmp_hist_router.router)
app.include_router(inaud_rgu_mst_list_router.router)
app.include_router(inaud_rgu_dtl_list_router.router)
app.include_router(inaud_rgu_hist_router.router)
app.include_router(inaud_rgu_ins_router.router)
app.include_router(inaud_rgu_del_router.router)

#자재 관리 - 현재고현황
app.include_router(inaud_stk_list_router.router)
app.include_router(inaud_stk_dtl_list_router.router)
app.include_router(inaud_stk_loc_list_router.router)

#자재 관리 - 월재고마감
app.include_router(inaud_mon_clz_list_router.router)
app.include_router(inaud_stk_mon_clz_router.router)

#자재 관리 - LOT 정추적
app.include_router(inaud_lot_pre_trck_router.router)
app.include_router(inaud_lot_pre_trck_prod_list_router.router)
app.include_router(inaud_lot_pre_trck_lot_list_router.router)


#자재 관리 - LOT 역추적
app.include_router(inaud_lot_bck_trck_router.router)
app.include_router(inaud_lot_bck_trck_lot_list_router.router)
app.include_router(inaud_lot_bck_trck_use_list_router.router)


#자재 관리 - LOT 재고 
app.include_router(inaud_lot_stk_mst_router.router)
app.include_router(inaud_lot_stk_list_router.router)
app.include_router(inaud_lot_stk_list_dtl_router.router)


# 자재관리 - 자재청구 의뢰등록
app.include_router(comm_itm_rqst_router)

# 자재관리 - 자재청구 출고
app.include_router(comm_itm_out_router)

# 자재관리 - 자재청구 현황 (조회 전용)
app.include_router(comm_itm_rqst_status_router)

# ─────────────────────────콤보──────────────────────────────────────────────────────────────
# 콤보박스 
app.include_router(sys_cd_call_router)
app.include_router(cd_co_call_router)
app.include_router(cd_itm_call_router)
app.include_router(cd_eq_call_router)
app.include_router(cd_mold_call_router)
app.include_router(man_prod_call_router)

# ───────────────────────────────────────────────────────────────────────────────────────


# ─────────────────────────────
# 체크용 엔드포인트
# ─────────────────────────────
@app.get("/")
def root():
    return {"message": "✅ KSTD FastAPI 서버 정상 동작"}

@app.get("/ping")
def ping():
    return {"msg": "pong"}







