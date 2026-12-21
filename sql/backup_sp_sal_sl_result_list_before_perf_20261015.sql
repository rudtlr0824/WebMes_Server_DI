/*
Rollback definition captured from KSTD on 2026-10-15 before performance tuning.
This file is not applied automatically.
*/
ALTER PROCEDURE dbo.SP_SAL_SL_RESULT_LIST
(
      @CHNL_CD   VARCHAR(50)
    , @FM_DT     VARCHAR(10)   -- 'YYYY-MM-DD'
    , @TO_DT     VARCHAR(10)   -- 'YYYY-MM-DD'
    , @AREA_CD   VARCHAR(10)
)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT T1.SL_RLSE_NO
         , dbo.CD_SYS_CLSS_FNC(T2.CHNL_CD, 'L-003', T3.UOM_CD) AS UOM_NM
         , CONVERT(VARCHAR, T1.SL_RLSE_DT, 23) AS SL_RLSE_DT
         , CONVERT(VARCHAR, T1.DUE_DT, 23) AS DUE_DT
         , CONVERT(VARCHAR, T1.DUE_FX_DT, 23) AS DUE_FX_DT
         , T1.SL_CO_CD
         , dbo.CD_COMPANY_NM_FNC(T1.CHNL_CD, T1.SL_CO_CD) AS CO_NM
         , T1.SL_N1ST_CD
         , T11.SL_N1ST_NM
         , T1.SL_N2ND_CD
         , T12.SL_N2ND_NM
         , T3.ITM_CD
         , T3.ITM_NM
         , T3.ITM_SZ_NM
         , CONVERT(FLOAT, T2.SL_ITM_QTY) AS SL_ITM_QTY
         , T2.SL_ITM_PRC_DC_RT
         , T2.SL_ITM_PRC_DC_VAL AS ITM_PRC
         , CONVERT(FLOAT, T2.SL_ITM_AMT) AS SL_ITM_AMT
         , CONVERT(FLOAT, T2.SL_ITM_AMT * 0.1) AS SL_ITM_TAX_AMT
         , T2.SL_ITM_RMK
         , CONVERT(FLOAT, T2.SL_ITM_AMT * 1.1) AS SUM_AMT
         , T2.SL_ITM_PRC_VAL
         , T3.N1ST_ITM_GRP_NM
         , T31.MTRL_NM_NM
    FROM TB_SL_RLSE T1
      OUTER APPLY(
             SELECT TOP 1 CLSS_DESC AS SL_N1ST_NM
               FROM TB_SYS_CLSS_CD X
              WHERE X.CHNL_CD = T1.CHNL_CD
                AND X.CLSS_TP_CD = 'S-053'
                AND X.CLSS_CD = T1.SL_N1ST_CD
              ORDER BY X.USE_ST_DT DESC
         ) T11
      OUTER APPLY(
             SELECT TOP 1 CLSS_DESC AS SL_N2ND_NM
               FROM TB_SYS_CLSS_CD X
              WHERE X.CHNL_CD = T1.CHNL_CD
                AND X.CLSS_TP_CD = 'S-054'
                AND X.CLSS_CD = T1.SL_N2ND_CD
              ORDER BY X.USE_ST_DT DESC
         ) T12
       , TB_SL_RLSE_DTL T2
       , MV_TB_CD_ITM T3
      OUTER APPLY (
             SELECT CAR_TP_NM AS MTRL_NM_NM
               FROM TB_CD_CAR_TP X
              WHERE X.CHNL_CD = @CHNL_CD
                AND X.CAR_TP_CD = T3.MTRL_NM_CD
         ) T31
     WHERE 1 = 1
       AND T1.CHNL_CD = T2.CHNL_CD
       AND T1.CHNL_CD = T3.CHNL_CD
       AND T1.SL_RLSE_NO = T2.SL_RLSE_NO
       AND T2.SL_ITM_CD = T3.ITM_CD
       AND T1.CHNL_CD = @CHNL_CD
       AND T1.SL_RLSE_DT >= CAST(@FM_DT + ' 00:00:00' AS DATETIME)
       AND T1.SL_RLSE_DT <= CAST(@TO_DT + ' 23:59:59' AS DATETIME)
       AND T1.SL_AREA_CD = @AREA_CD;
END
