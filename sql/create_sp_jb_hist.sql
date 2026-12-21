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

    /* 조회기간과 채널을 먼저 적용하고 작업지시번호와 품목 단위로 상세를 통합한다. */
    SELECT X.CHNL_CD
         , X.LOT_DIV_NO
         , X.ITM_CD
         , MIN(X.PROD_PLN_DT) AS PROD_PLN_DT
         , SUM(ISNULL(X.LOT_DIV_QTY, 0)) AS LOT_DIV_QTY
         , MAX(X.ORD_NO) AS ORD_NO
         , MAX(X.LOT_DIV_RMK) AS LOT_DIV_RMK
      INTO #WORK_ORDER_BASE
      FROM dbo.TB_PROD_LOT_DIV X
     WHERE X.CHNL_CD = @CHNL_CD
       AND X.PROD_PLN_DT >= @FM_DT
       AND X.PROD_PLN_DT < DATEADD(DAY, 1, @TO_DT)
     GROUP BY X.CHNL_CD, X.LOT_DIV_NO, X.ITM_CD;

    CREATE CLUSTERED INDEX IX_WORK_ORDER_BASE
        ON #WORK_ORDER_BASE (CHNL_CD, LOT_DIV_NO, ITM_CD);

    /* 품목 뷰 전체를 확장하지 않고 화면에 필요한 단위코드만 한 번 조회한다. */
    SELECT X.CHNL_CD
         , X.CLSS_CD
         , X.CLSS_DESC
      INTO #UOM_CODE
      FROM dbo.TB_SYS_CLSS_CD X
     WHERE X.CHNL_CD = @CHNL_CD
       AND X.CLSS_TP_CD = 'L-003'
       AND X.USE_ST_DT <= GETDATE()
       AND X.USE_END_DT >= GETDATE();

    /* 상태코드는 결과 행마다 조회하지 않고 코드별 최신값을 준비한다. */
    SELECT S.CLSS_CD
         , S.CLSS_DESC
      INTO #JB_STATUS
      FROM
      (
          SELECT X.CLSS_CD
               , X.CLSS_DESC
               , ROW_NUMBER() OVER
                 (
                     PARTITION BY X.CLSS_CD
                     ORDER BY X.USE_ST_DT DESC
                 ) AS RN
            FROM dbo.TB_SYS_CLSS_CD X
           WHERE X.CHNL_CD = @CHNL_CD
             AND X.CLSS_TP_CD = 'L-1003'
             AND ISNULL(X.DELT_FLG, 'N') = 'N'
      ) S
     WHERE S.RN = 1;

    /* 필터링된 작업지시에 품목, 단위, 수주 거래처 정보만 결합한다. */
    SELECT L.CHNL_CD
         , L.LOT_DIV_NO
         , L.PROD_PLN_DT
         , L.ITM_CD
         , L.LOT_DIV_QTY
         , L.ORD_NO
         , L.LOT_DIV_RMK
         , I.ITM_NM
         , I.ITM_SZ_NM
         , U.CLSS_DESC AS UOM_NM
         , C.CO_NM
      INTO #WORK_ORDER
      FROM #WORK_ORDER_BASE L
      JOIN dbo.TB_CD_ITM I
        ON I.CHNL_CD = L.CHNL_CD
       AND I.ITM_CD  = L.ITM_CD
      LEFT JOIN #UOM_CODE U
        ON U.CHNL_CD = I.CHNL_CD
       AND U.CLSS_CD = I.UOM_CD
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

    /* 대상 작업지시의 실적만 한 번 추출하여 작업지시별 반복 탐색을 제거한다. */
    SELECT R.CHNL_CD
         , R.PROD_ORD_NO
         , R.PROD_ORD_SEQ
         , R.ROUT_ITM_CD
         , R.ITM_QTY
         , R.CLZ_FLG
      INTO #FPRF_RESULT
      FROM dbo.TB_FPRF_N2ND_STEP_ROUT R
      JOIN
      (
          SELECT W.CHNL_CD
               , W.LOT_DIV_NO
            FROM #WORK_ORDER W
           GROUP BY W.CHNL_CD, W.LOT_DIV_NO
      ) W
        ON W.CHNL_CD    = R.CHNL_CD
       AND W.LOT_DIV_NO = R.PROD_ORD_NO
     WHERE R.CHNL_CD = @CHNL_CD
    OPTION (HASH JOIN);

    CREATE CLUSTERED INDEX IX_FPRF_RESULT
        ON #FPRF_RESULT (CHNL_CD, PROD_ORD_NO, ROUT_ITM_CD);

    /* 작업지시와 품목별 생산 공정 및 등록 실적을 상세순번 그대로 결합한다. */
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
      JOIN #FPRF_RESULT R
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
      LEFT JOIN #JB_STATUS ST
        ON ST.CLSS_CD = CASE
                            WHEN ISNULL(RS.FINAL_RESULT_CNT, 0) > 0
                             AND ISNULL(RS.FINAL_OPEN_CNT, 0) = 0 THEN '300'
                            WHEN ISNULL(RS.RESULT_CNT, 0) > 0 THEN '200'
                            ELSE '100'
                        END
     ORDER BY W.PROD_PLN_DT DESC, W.LOT_DIV_NO DESC, W.ITM_CD;
END;
GO
