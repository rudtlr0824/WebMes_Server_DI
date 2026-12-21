-- REVIEW ONLY: not applied to KSTD. Changes only the history SELECT procedure.
-- Run in KSTD after internal review. Existing parameters/columns/order are preserved.
-- ITM_GRP_NM means L-001 classification, not N1ST/N2ND item group.
ALTER PROCEDURE dbo.SP_COMM_ITM_OUT_HIST_LIST
      @CHNL_CD VARCHAR(50)
    , @RQST_ITM_NO VARCHAR(50)
AS
BEGIN
    SET NOCOUNT ON;

    IF NULLIF(LTRIM(RTRIM(@CHNL_CD)), '') IS NULL
       OR NULLIF(LTRIM(RTRIM(@RQST_ITM_NO)), '') IS NULL
    BEGIN
        RAISERROR(N'채널코드와 청구번호는 필수입니다.',16,1);
        RETURN;
    END;

    -- BEGIN PREVIEW QUERY (SELECT only; used by the read-only validation runner)
    ;WITH OUT_SUM AS
    (
        SELECT D.CHNL_CD, D.ORD_NO AS RQST_ITM_NO,
               D.ORD_SEQ AS RQST_ITM_SEQ,
               SUM(CONVERT(DECIMAL(38,5), ISNULL(D.INAUD_QTY,0))) AS OUT_QTY
        FROM dbo.TB_INAUD_DTL D
        INNER JOIN dbo.TB_INAUD_MAST M
          ON M.CHNL_CD = D.CHNL_CD AND M.INSRL_NO = D.INSRL_NO
        WHERE D.CHNL_CD = @CHNL_CD
          AND D.ORD_NO = @RQST_ITM_NO
          AND D.INAUD_CD = 'IBM'
          AND M.ORD_TP_CD = 'IBM'
          AND M.IO_CD = 'O'
        GROUP BY D.CHNL_CD, D.ORD_NO, D.ORD_SEQ
    )
    SELECT ROW_NUMBER() OVER
           (ORDER BY M.INAUD_DT DESC, D.INSRL_NO DESC, D.INSRL_SEQ DESC) AS RN
         , D.CHNL_CD
         , D.INSRL_NO
         , D.INSRL_SEQ
         , CONVERT(VARCHAR(10),M.INAUD_DT,23) AS INAUD_DT
         , D.ORD_NO AS RQST_ITM_NO
         , D.ORD_SEQ AS RQST_ITM_SEQ
         , D.ITM_CD
         , I.ITM_NM
         , I.ITM_SZ_NM
         , I.UOM_CD
         , CONVERT(DECIMAL(18,5),ISNULL(D.INAUD_QTY,0)) AS INAUD_QTY
         , D.LOC_CD
         , D.INAUD_RMK
         , D.CLZ_FLG
         , M.RQST_EMPE_ID
         , M.AREA_CD
         , M.INAUD_CLZ_DT
         , D.CRE_USR_ID
         , D.CRE_DT
         , D.UPD_USR_ID
         , D.UPD_DT
         -- New fields. Do not replace the per-issue INAUD_QTY or INAUD_RMK.
         , CONVERT(VARCHAR(10),Q.RQST_DT,23) AS RQST_DT
         , C.CLSS_DESC AS ITM_GRP_NM
         , CASE WHEN R.RQST_ITM_SEQ IS NULL THEN NULL
                ELSE CONVERT(DECIMAL(25,13),ISNULL(R.RQST_ITM_QTY,0)) END AS RQST_ITM_QTY
         , CASE WHEN R.RQST_ITM_SEQ IS NULL THEN NULL
                ELSE CONVERT(DECIMAL(25,13),ISNULL(R.RQST_ITM_QTY,0) - ISNULL(O.OUT_QTY,0)) END AS RMN_QTY
         , R.RQST_ITM_RSN
         , Q.RQST_DEPT_ID
         , Q.RQST_USR_ID
         , R.RQST_ITM_RMK
    FROM dbo.TB_INAUD_DTL D
    INNER JOIN dbo.TB_INAUD_MAST M
      ON M.CHNL_CD = D.CHNL_CD AND M.INSRL_NO = D.INSRL_NO
    LEFT JOIN dbo.TB_CD_ITM I
      ON I.CHNL_CD = D.CHNL_CD AND I.ITM_CD = D.ITM_CD
    LEFT JOIN dbo.TB_COMM_ITM_RQST Q
      ON Q.CHNL_CD = D.CHNL_CD AND Q.RQST_ITM_NO = D.ORD_NO
    LEFT JOIN dbo.TB_COMM_ITM_RQST_DTL R
      ON R.CHNL_CD = D.CHNL_CD AND R.RQST_ITM_NO = D.ORD_NO
     AND R.RQST_ITM_SEQ = D.ORD_SEQ
    LEFT JOIN OUT_SUM O
      ON O.CHNL_CD = D.CHNL_CD AND O.RQST_ITM_NO = D.ORD_NO
     AND O.RQST_ITM_SEQ = D.ORD_SEQ
    -- One currently valid classification name; avoid multiplying history rows
    -- when validity periods overlap. Same L-001 source as MV_TB_CD_ITM.
    OUTER APPLY
    (
        SELECT TOP (1) X.CLSS_DESC
        FROM dbo.TB_SYS_CLSS_CD X
        WHERE X.CHNL_CD = I.CHNL_CD
          AND X.CLSS_TP_CD = 'L-001'
          AND X.CLSS_CD = I.ITM_GRP_CLSS_CD
          AND X.USE_ST_DT <= GETDATE() AND X.USE_END_DT >= GETDATE()
          AND X.DELT_FLG = 'N'
        ORDER BY X.USE_ST_DT DESC, X.USE_END_DT DESC, X.CLSS_DESC
    ) C
    WHERE D.CHNL_CD = @CHNL_CD
      AND D.ORD_NO = @RQST_ITM_NO
      AND D.INAUD_CD = 'IBM'
      AND M.ORD_TP_CD = 'IBM'
      AND M.IO_CD = 'O'
    ORDER BY M.INAUD_DT DESC, D.INSRL_NO DESC, D.INSRL_SEQ DESC;
    -- END PREVIEW QUERY
END;
