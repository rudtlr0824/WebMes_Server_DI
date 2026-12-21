/*
    KSTD.dbo.SP_JB_HIST 성능 개선 적용 전 백업
    DB modify_date: 2026-10-09 13:44:28.857
    원본 정의 SHA-256: af909a252d09c99fd1add5c2dd9892e0cc139d7ae6181a235e3e01b3bd72bde2
    복구 방법: KSTD DB에서 이 파일을 실행한다.
*/
ALTER PROCEDURE dbo.SP_JB_HIST
(
      @CHNL_CD VARCHAR(50)
    , @FM_DT   DATE
    , @TO_DT   DATE
    , @SEARCH  NVARCHAR(200) = NULL
)
AS
BEGIN
    SET NOCOUNT ON;

    SET @SEARCH = NULLIF(LTRIM(RTRIM(@SEARCH)), N'');

    /* 실적 테이블에 상세순번이 없으므로 작업지시번호+품목 단위로 상세를 통합한다. */
    SELECT L.CHNL_CD
             , L.LOT_DIV_NO
             , L.PROD_PLN_DT
             , L.ITM_CD
             , L.LOT_DIV_QTY
             , L.ORD_NO
             , L.LOT_DIV_RMK
             , I.ITM_NM
             , I.ITM_SZ_NM
             , I.UOM_NM
             , C.CO_NM
      INTO #WORK_ORDER
          FROM
          (
              SELECT X.CHNL_CD
                   , X.LOT_DIV_NO
                   , X.ITM_CD
                   , MIN(X.PROD_PLN_DT) AS PROD_PLN_DT
                   , SUM(ISNULL(X.LOT_DIV_QTY, 0)) AS LOT_DIV_QTY
                   , MAX(X.ORD_NO) AS ORD_NO
                   , MAX(X.LOT_DIV_RMK) AS LOT_DIV_RMK
                FROM dbo.TB_PROD_LOT_DIV X
               WHERE X.CHNL_CD = @CHNL_CD
                 AND X.PROD_PLN_DT >= @FM_DT
                 AND X.PROD_PLN_DT < DATEADD(DAY, 1, @TO_DT)
               GROUP BY X.CHNL_CD, X.LOT_DIV_NO, X.ITM_CD
          ) L
          JOIN dbo.MV_TB_CD_ITM I
            ON I.CHNL_CD = L.CHNL_CD
           AND I.ITM_CD  = L.ITM_CD
          LEFT JOIN dbo.TB_SL_RLSE S
            ON S.CHNL_CD    = L.CHNL_CD
           AND S.SL_RLSE_NO = L.ORD_NO
          LEFT JOIN dbo.TB_CD_CO C
            ON C.CHNL_CD = S.CHNL_CD
           AND C.CO_NO   = S.SL_CO_CD
         WHERE @SEARCH IS NULL
                OR L.LOT_DIV_NO LIKE N'%' + @SEARCH + N'%'
                OR L.ITM_CD LIKE N'%' + @SEARCH + N'%'
                OR I.ITM_NM LIKE N'%' + @SEARCH + N'%'
                OR L.ORD_NO LIKE N'%' + @SEARCH + N'%';

    CREATE CLUSTERED INDEX IX_WORK_ORDER
        ON #WORK_ORDER (CHNL_CD, LOT_DIV_NO, ITM_CD);

    /* 작업지시·품목별 생성 공정과 등록 실적을 한 번만 결합한다. */
    SELECT W.CHNL_CD
             , W.LOT_DIV_NO
             , W.ITM_CD
             , R.PROD_ORD_SEQ
             , R.ITM_QTY
             , R.CLZ_FLG
             , MAX(M.ROUT_SEQ) OVER
               (
                   PARTITION BY W.CHNL_CD, W.LOT_DIV_NO, W.ITM_CD
               ) AS FINAL_ROUT_SEQ
             , M.ROUT_SEQ
      INTO #ROUTE_RESULT
          FROM #WORK_ORDER W
          JOIN dbo.TB_FPRF_N2ND_STEP_ROUT R
            ON R.CHNL_CD     = W.CHNL_CD
           AND R.PROD_ORD_NO = W.LOT_DIV_NO
          JOIN dbo.TB_PROD_ROUT_ITM_MAP M
            ON M.CHNL_CD     = R.CHNL_CD
           AND M.ITM_CD      = W.ITM_CD
           AND M.ROUT_ITM_CD = R.ROUT_ITM_CD;

    /* 수량은 기준행을 제외한 최종 공정만 합산하고, 마감은 기준행을 포함하여 판단한다. */
    SELECT CHNL_CD
             , LOT_DIV_NO
             , ITM_CD
             , SUM(CASE WHEN PROD_ORD_SEQ > 1 THEN 1 ELSE 0 END) AS RESULT_CNT
             , SUM(CASE WHEN ROUT_SEQ = FINAL_ROUT_SEQ AND PROD_ORD_SEQ > 1 THEN 1 ELSE 0 END) AS FINAL_RESULT_CNT
             , SUM(CASE WHEN ROUT_SEQ = FINAL_ROUT_SEQ AND ISNULL(CLZ_FLG, 'N') <> 'Y' THEN 1 ELSE 0 END) AS FINAL_OPEN_CNT
             , SUM(CASE WHEN ROUT_SEQ = FINAL_ROUT_SEQ AND PROD_ORD_SEQ > 1 THEN ISNULL(ITM_QTY, 0) ELSE 0 END) AS PROD_QTY
      INTO #RESULT_SUM
          FROM #ROUTE_RESULT
         GROUP BY CHNL_CD, LOT_DIV_NO, ITM_CD;

    SELECT CONVERT(VARCHAR(10), W.PROD_PLN_DT, 23) AS ORD_DT
         , W.LOT_DIV_NO AS JB_ORD_NO
         , ISNULL(ST.CLSS_DESC, '') AS JB_STATUS
         , W.ITM_CD
         , ISNULL(W.ITM_NM, '') AS ITM_NM
         , ISNULL(W.ITM_SZ_NM, '') AS ITM_SZ_NM
         , ISNULL(W.UOM_NM, '') AS UOM_NM
         , ISNULL(W.ORD_NO, '') AS ORD_NO
         , ISNULL(W.LOT_DIV_QTY, 0) AS ORD_QTY
         , ISNULL(RS.PROD_QTY, 0) AS PROD_QTY
         , ISNULL(W.CO_NM, '') AS CO_NM
         , ISNULL(W.LOT_DIV_RMK, '') AS REMARK
      FROM #WORK_ORDER W
      LEFT JOIN #RESULT_SUM RS
        ON RS.CHNL_CD     = W.CHNL_CD
       AND RS.LOT_DIV_NO  = W.LOT_DIV_NO
       AND RS.ITM_CD      = W.ITM_CD
      CROSS APPLY
      (
          SELECT CASE
                     WHEN ISNULL(RS.FINAL_RESULT_CNT, 0) > 0
                      AND ISNULL(RS.FINAL_OPEN_CNT, 0) = 0 THEN '300'
                     WHEN ISNULL(RS.RESULT_CNT, 0) > 0 THEN '200'
                     ELSE '100'
                 END AS STATUS_CD
      ) SC
      OUTER APPLY
      (
          SELECT TOP 1 X.CLSS_DESC
            FROM dbo.TB_SYS_CLSS_CD X
           WHERE X.CHNL_CD    = W.CHNL_CD
             AND X.CLSS_TP_CD = 'L-1003'
             AND X.CLSS_CD    = SC.STATUS_CD
             AND ISNULL(X.DELT_FLG, 'N') = 'N'
           ORDER BY X.USE_ST_DT DESC
      ) ST
     ORDER BY W.PROD_PLN_DT DESC, W.LOT_DIV_NO DESC, W.ITM_CD;
END;
GO
