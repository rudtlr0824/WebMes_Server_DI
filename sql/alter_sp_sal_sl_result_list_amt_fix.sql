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

    DECLARE @FM_DATETIME DATETIME = CAST(@FM_DT + ' 00:00:00' AS DATETIME);
    DECLARE @TO_DATETIME DATETIME = CAST(@TO_DT + ' 23:59:59' AS DATETIME);

    SELECT X.CLSS_TP_CD
         , X.CLSS_CD
         , X.CLSS_DESC
         , ROW_NUMBER() OVER
           (
               PARTITION BY X.CLSS_TP_CD, X.CLSS_CD
               ORDER BY X.USE_ST_DT DESC
           ) AS RN
      INTO #SL_RESULT_CLASS
      FROM TB_SYS_CLSS_CD AS X
     WHERE X.CHNL_CD = @CHNL_CD
       AND
       (
           X.CLSS_TP_CD IN ('S-053', 'S-054')
           OR
           (
               X.CLSS_TP_CD = 'L-003'
               AND X.USE_ST_DT <= GETDATE()
               AND X.USE_END_DT >= GETDATE()
               AND X.DELT_FLG = 'N'
           )
       );

    SELECT DISTINCT X.CO_NO
      INTO #SL_RESULT_TAX_EXEMPT_CO
      FROM TB_CD_CO_TP AS X
     WHERE X.CHNL_CD = @CHNL_CD
       AND X.CO_TP_CD = 'IR';

    SELECT T1.SL_RLSE_NO
         , T13.CLSS_DESC AS UOM_NM
         , CONVERT(VARCHAR, T1.SL_RLSE_DT, 23) AS SL_RLSE_DT
         , CONVERT(VARCHAR, T1.DUE_DT, 23) AS DUE_DT
         , CONVERT(VARCHAR, T1.DUE_FX_DT, 23) AS DUE_FX_DT
         , T1.SL_CO_CD
         , ISNULL(T4.ABBR_NM, T4.CO_NM) AS CO_NM
         , T1.SL_N1ST_CD
         , T11.CLSS_DESC AS SL_N1ST_NM
         , T1.SL_N2ND_CD
         , T12.CLSS_DESC AS SL_N2ND_NM
         , T3.ITM_CD
         , T3.ITM_NM
         , T3.ITM_SZ_NM
         , CONVERT(FLOAT, T2.SL_ITM_QTY) AS SL_ITM_QTY
         , T2.SL_ITM_PRC_DC_RT
         , T2.SL_ITM_PRC_DC_VAL AS ITM_PRC
         , CONVERT(FLOAT, T20.SL_ITM_AMT) AS SL_ITM_AMT
         , CONVERT(FLOAT, T21.SL_ITM_TAX_AMT) AS SL_ITM_TAX_AMT
         , T2.SL_ITM_RMK
         , CONVERT(FLOAT, T20.SL_ITM_AMT + T21.SL_ITM_TAX_AMT) AS SUM_AMT
         , T2.SL_ITM_PRC_VAL
         , T30.N1ST_ITM_GRP_NM
         , T31.MTRL_NM_NM
      FROM TB_SL_RLSE AS T1
      JOIN TB_SL_RLSE_DTL AS T2
        ON T2.CHNL_CD = T1.CHNL_CD
       AND T2.SL_RLSE_NO = T1.SL_RLSE_NO
      JOIN TB_CD_ITM AS T3
        ON T3.CHNL_CD = T2.CHNL_CD
       AND T3.ITM_CD = T2.SL_ITM_CD
      LEFT JOIN TB_CD_CO AS T4
        ON T4.CHNL_CD = T1.CHNL_CD
       AND T4.CO_NO = T1.SL_CO_CD
      LEFT JOIN #SL_RESULT_CLASS AS T11
        ON T11.CLSS_TP_CD = 'S-053'
       AND T11.CLSS_CD = T1.SL_N1ST_CD
       AND T11.RN = 1
      LEFT JOIN #SL_RESULT_CLASS AS T12
        ON T12.CLSS_TP_CD = 'S-054'
       AND T12.CLSS_CD = T1.SL_N2ND_CD
       AND T12.RN = 1
      LEFT JOIN #SL_RESULT_CLASS AS T13
        ON T13.CLSS_TP_CD = 'L-003'
       AND T13.CLSS_CD = T3.UOM_CD
       AND T13.RN = 1
      LEFT JOIN #SL_RESULT_TAX_EXEMPT_CO AS T14
        ON T14.CO_NO = T1.SL_CO_CD
      CROSS APPLY
      (
          SELECT CAST
                 (
                     COALESCE
                     (
                         T2.SL_ITM_AMT,
                         T2.SL_ITM_QTY * T2.SL_ITM_PRC_VAL
                     ) AS NUMERIC(18, 3)
                 ) AS SL_ITM_AMT
      ) AS T20
      CROSS APPLY
      (
          SELECT CAST
                 (
                     COALESCE
                     (
                         T2.SL_ITM_TAX_AMT,
                         CASE
                             WHEN T14.CO_NO IS NOT NULL THEN 0
                             ELSE ROUND(T20.SL_ITM_AMT * CAST(0.1 AS NUMERIC(2, 1)), 0)
                         END
                     ) AS NUMERIC(18, 3)
                 ) AS SL_ITM_TAX_AMT
      ) AS T21
      OUTER APPLY
      (
          SELECT X.ITM_GRP_NM AS N1ST_ITM_GRP_NM
            FROM TB_CD_ITM_GRP AS X
           WHERE X.CHNL_CD = T3.CHNL_CD
             AND X.ITM_GRP_CLSS_CD = T3.ITM_GRP_CLSS_CD
             AND X.ITM_GRP_CD = T3.N1ST_ITM_GRP_CD
             AND X.PRNT_ITM_GRP_CD = 'T'
      ) AS T30
      OUTER APPLY
      (
          SELECT X.CAR_TP_NM AS MTRL_NM_NM
            FROM TB_CD_CAR_TP AS X
           WHERE X.CHNL_CD = @CHNL_CD
             AND X.CAR_TP_CD = T3.MTRL_NM_CD
      ) AS T31
     WHERE T1.CHNL_CD = @CHNL_CD
       AND T1.SL_RLSE_DT >= @FM_DATETIME
       AND T1.SL_RLSE_DT <= @TO_DATETIME
       AND T1.SL_AREA_CD = @AREA_CD
    OPTION (RECOMPILE);
END

