/*
Rollback definition captured from KSTD on 2026-10-15 before performance tuning.
KSTD modify_date before tuning: 2026-06-23 14:34:35.320
This file is not applied automatically.
*/
ALTER PROCEDURE [dbo].[SP_MAN_PROD_ORDER_MST_LIST]
@CHNL_CD varchar(50), @FM_DT varchar(10), @TO_DT varchar(10)
WITH EXEC AS CALLER
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
          T1.SL_RLSE_NO
        , T2.SL_RLSE_SEQ
        , CONVERT(VARCHAR, T1.SL_RLSE_DT, 23) AS SL_RLSE_DT
        , CONVERT(VARCHAR, T1.DUE_DT, 23) AS DUE_DT
        , CONVERT(VARCHAR, T1.DUE_FX_DT, 23) AS DUE_FX_DT
        , T1.SL_CO_CD
        , dbo.CD_COMPANY_NM_FNC(T1.CHNL_CD, T1.SL_CO_CD) AS CO_NM
        , T2.SL_ITM_CD AS ITM_CD
        , T3.ITM_NM
        , T3.ITM_SZ_NM
        , T2.SL_ITM_QTY
        , T1.CHNL_CD
        , T21.LOT_DIV_SEQ
        , T3.N1ST_ITM_GRP_NM
        , T31.MTRL_NM_NM
        , T32.ITM_QTY
        , T3.UOM_NM
        , T2.SL_ITM_RMK
    FROM TB_SL_RLSE T1
       , TB_SL_RLSE_DTL T2
         OUTER APPLY (
             SELECT COUNT(LOT_DIV_SEQ) AS LOT_DIV_SEQ
                  , CHNL_CD
               FROM TB_PROD_LOT_DIV X
              WHERE 1 = 1
                AND X.CHNL_CD     = T2.CHNL_CD
                AND X.PROD_ORD_NO = T2.SL_RLSE_NO
                AND X.ORD_SEQ     = T2.SL_RLSE_SEQ
              GROUP BY CHNL_CD
         ) AS T21
       , MV_TB_CD_ITM T3
         OUTER APPLY (
             SELECT X.CAR_TP_NM AS MTRL_NM_NM
               FROM TB_CD_CAR_TP X
              WHERE X.CHNL_CD   = T3.CHNL_CD
                AND X.CAR_TP_CD = T3.MTRL_NM_CD
         ) T31
         OUTER APPLY (
             SELECT ISNULL(ITM_QTY, 0) AS ITM_QTY
               FROM TB_INVT_DLY_STK X
              WHERE 1 = 1
                AND X.CHNL_CD = T3.CHNL_CD
                AND X.AREA_CD = '001'
                AND X.ITM_CD  = T3.ITM_CD
         ) T32
    WHERE 1 = 1
      AND T1.CHNL_CD     = @CHNL_CD
      AND T1.CHNL_CD     = T2.CHNL_CD
      AND T1.CHNL_CD     = T3.CHNL_CD
      AND T1.SL_RLSE_NO  = T2.SL_RLSE_NO
      AND T2.SL_ITM_CD   = T3.ITM_CD
--      AND T1.SL_N1ST_CD != '002'
--      AND COALESCE(T2.PROD_NO_FLG, '') != 'Y'
      AND T1.CRE_DT >= CAST(CONVERT(VARCHAR, CAST(@FM_DT AS DATETIME), 112) + ' 00:00:00' AS DATETIME)
      AND T1.CRE_DT <= CAST(CONVERT(VARCHAR, CAST(@TO_DT AS DATETIME), 112) + ' 23:59:59' AS DATETIME)
    ORDER BY T1.SL_RLSE_NO, T2.SL_RLSE_SEQ;
END

