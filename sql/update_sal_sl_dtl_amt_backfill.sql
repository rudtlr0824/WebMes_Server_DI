/*
Reviewed correction script for WEB MES channel C250915-SY.

SAFETY:
  - This file has not been executed.
  - It stops unless @APPLY_CHANGE is deliberately changed to 1.
  - It backs up every target row before UPDATE.
  - It never targets another channel.
*/
SET NOCOUNT ON;
SET XACT_ABORT ON;

DECLARE @APPLY_CHANGE bit = 0;
DECLARE @CHNL_CD varchar(25) = 'C250915-SY';
DECLARE @EXPECTED_COUNT bigint = 246;
DECLARE @EXPECTED_TOTAL decimal(38, 3) = 949283330.000;

IF @APPLY_CHANGE <> 1
    THROW 50001, 'Review complete: set @APPLY_CHANGE to 1 only after approval.', 1;

IF OBJECT_ID('dbo.BAK_TB_SL_RLSE_DTL_AMT_20261015', 'U') IS NOT NULL
    THROW 50002, 'Backup table dbo.BAK_TB_SL_RLSE_DTL_AMT_20261015 already exists.', 1;

BEGIN TRANSACTION;

DECLARE @CURRENT_COUNT bigint;
DECLARE @CURRENT_TOTAL decimal(38, 3);

SELECT @CURRENT_COUNT = COUNT_BIG(*),
       @CURRENT_TOTAL = SUM(CAST(D.SL_ITM_QTY * D.SL_ITM_PRC_VAL AS decimal(38, 3)))
  FROM dbo.TB_SL_RLSE_DTL AS D WITH (UPDLOCK, HOLDLOCK)
 WHERE D.CHNL_CD = @CHNL_CD
   AND D.SL_ITM_AMT IS NULL
   AND D.SL_ITM_QTY IS NOT NULL
   AND D.SL_ITM_QTY <> 0
   AND D.SL_ITM_PRC_VAL IS NOT NULL
   AND D.SL_ITM_PRC_VAL <> 0
   AND CAST(D.SL_ITM_QTY * D.SL_ITM_PRC_VAL AS numeric(18, 3)) <> 0;

IF @CURRENT_COUNT <> @EXPECTED_COUNT OR @CURRENT_TOTAL <> @EXPECTED_TOTAL
    THROW 50004, 'Candidate count or expected total changed. Transaction rolled back.', 1;

-- 1. Back up the exact rows selected for correction.
SELECT D.*,
       CAST(D.SL_ITM_QTY * D.SL_ITM_PRC_VAL AS numeric(18, 3)) AS EXPECTED_AMT,
       SYSDATETIME() AS BACKUP_DT
  INTO dbo.BAK_TB_SL_RLSE_DTL_AMT_20261015
  FROM dbo.TB_SL_RLSE_DTL AS D WITH (UPDLOCK, HOLDLOCK)
 WHERE D.CHNL_CD = @CHNL_CD
   AND D.SL_ITM_AMT IS NULL
   AND D.SL_ITM_QTY IS NOT NULL
   AND D.SL_ITM_QTY <> 0
   AND D.SL_ITM_PRC_VAL IS NOT NULL
   AND D.SL_ITM_PRC_VAL <> 0
   AND CAST(D.SL_ITM_QTY * D.SL_ITM_PRC_VAL AS numeric(18, 3)) <> 0;

DECLARE @BACKUP_COUNT bigint = @@ROWCOUNT;

IF @BACKUP_COUNT <> @EXPECTED_COUNT
    THROW 50005, 'Backup row count differs from the reviewed count. Transaction rolled back.', 1;

-- 2. Apply the reviewed calculation without changing existing audit columns.
UPDATE D
   SET D.SL_ITM_AMT = CAST(
           D.SL_ITM_QTY * D.SL_ITM_PRC_VAL AS numeric(18, 3)
       )
  FROM dbo.TB_SL_RLSE_DTL AS D
  JOIN dbo.BAK_TB_SL_RLSE_DTL_AMT_20261015 AS B
    ON B.CHNL_CD = D.CHNL_CD
   AND B.SL_RLSE_NO = D.SL_RLSE_NO
   AND B.SL_RLSE_SEQ = D.SL_RLSE_SEQ
 WHERE D.CHNL_CD = @CHNL_CD
   AND D.SL_ITM_AMT IS NULL;

DECLARE @UPDATE_COUNT bigint = @@ROWCOUNT;

IF @UPDATE_COUNT <> @BACKUP_COUNT
    THROW 50003, 'Backup and update row counts differ. Transaction rolled back.', 1;

-- 3. Before/after verification. DIFFERENCE must be 0.000 for every row.
SELECT B.CHNL_CD,
       B.SL_RLSE_NO,
       B.SL_RLSE_SEQ,
       B.SL_ITM_CD,
       B.SL_ITM_AMT AS BEFORE_AMT,
       D.SL_ITM_AMT AS AFTER_AMT,
       B.EXPECTED_AMT,
       CAST(D.SL_ITM_AMT - B.EXPECTED_AMT AS numeric(18, 3)) AS DIFFERENCE
  FROM dbo.BAK_TB_SL_RLSE_DTL_AMT_20261015 AS B
  JOIN dbo.TB_SL_RLSE_DTL AS D
    ON D.CHNL_CD = B.CHNL_CD
   AND D.SL_RLSE_NO = B.SL_RLSE_NO
   AND D.SL_RLSE_SEQ = B.SL_RLSE_SEQ
 ORDER BY B.SL_RLSE_NO, B.SL_RLSE_SEQ;

SELECT @BACKUP_COUNT AS BACKUP_COUNT,
       @UPDATE_COUNT AS UPDATE_COUNT,
       SUM(CASE WHEN D.SL_ITM_AMT = B.EXPECTED_AMT THEN 1 ELSE 0 END) AS VERIFIED_COUNT
  FROM dbo.BAK_TB_SL_RLSE_DTL_AMT_20261015 AS B
  JOIN dbo.TB_SL_RLSE_DTL AS D
    ON D.CHNL_CD = B.CHNL_CD
   AND D.SL_RLSE_NO = B.SL_RLSE_NO
   AND D.SL_RLSE_SEQ = B.SL_RLSE_SEQ;

COMMIT TRANSACTION;
