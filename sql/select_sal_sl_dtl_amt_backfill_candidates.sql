/*
Read-only review for WEB MES sales-detail amount correction.
No data is changed by this script.

The affected WEB MES channel confirmed on 2026-10-15 is C250915-SY.
Keep @CHNL_CD scoped to the reviewed channel; do not remove this condition.
*/
DECLARE @CHNL_CD varchar(25) = 'C250915-SY';

-- 1. Candidate detail: NULL is included because the insert defect stores NULL,
--    while SP_SAL_SL_DTL_LIST exposes it as zero through ISNULL.
SELECT D.CHNL_CD,
       D.SL_RLSE_NO,
       D.SL_RLSE_SEQ,
       D.SL_ITM_CD,
       D.SL_ITM_QTY,
       D.SL_ITM_PRC_VAL,
       D.SL_ITM_AMT AS CURRENT_AMT,
       CAST(D.SL_ITM_QTY * D.SL_ITM_PRC_VAL AS numeric(18, 3)) AS EXPECTED_AMT,
       D.CRE_USR_ID,
       D.CRE_DT,
       D.UPD_USR_ID,
       D.UPD_DT
  FROM dbo.TB_SL_RLSE_DTL AS D
 WHERE D.CHNL_CD = @CHNL_CD
   AND ISNULL(D.SL_ITM_AMT, 0) = 0
   AND D.SL_ITM_QTY IS NOT NULL
   AND D.SL_ITM_QTY <> 0
   AND D.SL_ITM_PRC_VAL IS NOT NULL
   AND D.SL_ITM_PRC_VAL <> 0
   AND CAST(D.SL_ITM_QTY * D.SL_ITM_PRC_VAL AS numeric(18, 3)) <> 0
 ORDER BY D.SL_RLSE_NO, D.SL_RLSE_SEQ;

-- 2. Reviewed-channel count and amount summary.
SELECT D.CHNL_CD,
       COUNT_BIG(*) AS TARGET_COUNT,
       SUM(CASE WHEN D.SL_ITM_AMT IS NULL THEN 1 ELSE 0 END) AS NULL_COUNT,
       SUM(CASE WHEN D.SL_ITM_AMT = 0 THEN 1 ELSE 0 END) AS ZERO_COUNT,
       SUM(CAST(ISNULL(D.SL_ITM_AMT, 0) AS decimal(38, 3))) AS CURRENT_TOTAL,
       SUM(CAST(D.SL_ITM_QTY * D.SL_ITM_PRC_VAL AS decimal(38, 3))) AS EXPECTED_TOTAL
  FROM dbo.TB_SL_RLSE_DTL AS D
 WHERE D.CHNL_CD = @CHNL_CD
   AND ISNULL(D.SL_ITM_AMT, 0) = 0
   AND D.SL_ITM_QTY IS NOT NULL
   AND D.SL_ITM_QTY <> 0
   AND D.SL_ITM_PRC_VAL IS NOT NULL
   AND D.SL_ITM_PRC_VAL <> 0
   AND CAST(D.SL_ITM_QTY * D.SL_ITM_PRC_VAL AS numeric(18, 3)) <> 0
 GROUP BY D.CHNL_CD;

-- 3. Cross-channel read-only comparison. This does not authorize correction
--    of any channel other than @CHNL_CD.
SELECT D.CHNL_CD,
       COUNT_BIG(*) AS TARGET_COUNT,
       SUM(CASE WHEN D.SL_ITM_AMT IS NULL THEN 1 ELSE 0 END) AS NULL_COUNT,
       SUM(CASE WHEN D.SL_ITM_AMT = 0 THEN 1 ELSE 0 END) AS ZERO_COUNT
  FROM dbo.TB_SL_RLSE_DTL AS D
 WHERE ISNULL(D.SL_ITM_AMT, 0) = 0
   AND D.SL_ITM_QTY IS NOT NULL
   AND D.SL_ITM_QTY <> 0
   AND D.SL_ITM_PRC_VAL IS NOT NULL
   AND D.SL_ITM_PRC_VAL <> 0
   AND CAST(D.SL_ITM_QTY * D.SL_ITM_PRC_VAL AS numeric(18, 3)) <> 0
 GROUP BY D.CHNL_CD
 ORDER BY D.CHNL_CD;

-- 4. Required sample verification.
SELECT D.CHNL_CD,
       D.SL_RLSE_NO,
       D.SL_RLSE_SEQ,
       D.SL_ITM_CD,
       D.SL_ITM_QTY,
       D.SL_ITM_PRC_VAL,
       D.SL_ITM_AMT AS CURRENT_AMT,
       CAST(D.SL_ITM_QTY * D.SL_ITM_PRC_VAL AS numeric(18, 3)) AS EXPECTED_AMT
  FROM dbo.TB_SL_RLSE_DTL AS D
 WHERE D.CHNL_CD = @CHNL_CD
   AND D.SL_RLSE_NO = 'S261007-0015'
   AND D.SL_ITM_CD = 'PRD-PRS-006';
