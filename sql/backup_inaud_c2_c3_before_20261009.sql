USE KSTD;
GO

/*
    C2/C3 deployment pre-change object backup
    Source database: KSTD
    Captured at: 2026-10-09 (Asia/Seoul)
    Restore scope: the five objects changed by fix_inaud_c2_c3_inspection_regular_receipt.sql
*/

/* INS_TB_INAUD_TMP | SQL_TRIGGER | DB modify_date 2024-06-13 15:01:20.807 | disabled=0 */
CREATE OR ALTER TRIGGER [dbo].[INS_TB_INAUD_TMP] ON [dbo].[TB_INAUD_TMP]
FOR INSERT
AS

DECLARE @SEQ int   
DECLARE @chnlCd varchar(50), @dt varchar(8), @insp_flg varchar(3)

UPDATE  TB_PUR_ORD_DTL
SET     PUR_IN_QTY = ISNULL(PUR_IN_QTY,0) + X.ITM_QTY
FROM    INSERTED X
WHERE   TB_PUR_ORD_DTL.PUR_ORD_NO = X.PUR_ORD_NO
AND     TB_PUR_ORD_DTL.PUR_ORD_SEQ = X.PUR_ORD_SEQ
AND     TB_PUR_ORD_DTL.CHNL_CD = X.CHNL_CD;

SELECT  @chnlCd   = CHNL_CD
      , @dt       = CONVERT(VARCHAR(8), INAUD_DT,112)
      , @insp_flg = INSP_FLG
FROM    INSERTED;

If  @insp_flg <> 'M' RETURN;

EXEC @SEQ = SP_SYS_SEQ @CHNLCD, '1', @dt

INSERT INTO TB_INAUD_MAST
      ( CHNL_CD, 
        INSRL_NO, 
        INAUD_DT, ORD_TP_CD, RQST_EMPE_ID, IO_CD, CO_CD, CRE_USR_ID, CRE_DT, UPD_USR_ID, UPD_DT, AREA_CD)
SELECT  CHNL_CD, 
        'I' + SUBSTRING(CONVERT(VARCHAR(8), INAUD_DT,112), 3, 6)  + '-' + FORMAT(@SEQ,'0000'), 
        INAUD_DT, 'RGU',     CRE_USR_ID,   'I',   CO_CD, CRE_USR_ID, CRE_DT, UPD_USR_ID, UPD_DT, AREA_CD
FROM    INSERTED;

INSERT INTO TB_INAUD_DTL
      ( CHNL_CD, 
        INSRL_NO, 
        INSRL_SEQ, INAUD_CD, ITM_CD, INAUD_QTY, ORD_NO,     ORD_SEQ,      CRE_USR_ID, CRE_DT, UPD_USR_ID, UPD_DT, LOC_CD, CO_NO, INAUD_PRC, INAUD_AMT, LOT_NO, PRV_ORD_NO, PRV_ORD_SEQ )
SELECT  CHNL_CD, 
        'I' + SUBSTRING(CONVERT(VARCHAR(8), INAUD_DT,112), 3, 6)  + '-' + FORMAT(@SEQ,'0000'), 
        1,         'RGU',    ITM_CD, ITM_QTY,   PUR_ORD_NO, PUR_ORD_SEQ,  CRE_USR_ID, CRE_DT, UPD_USR_ID, UPD_DT, LOC_CD, CO_CD, ITM_PRC,   ITM_AMT , LOT_NO, INAUD_TMP_NO, INAUD_TMP_SEQ
FROM    INSERTED;

INSERT INTO TB_INAUD_TMP_ITF
      ( CHNL_CD,      INAUD_TMP_NO, INAUD_TMP_SEQ, INSRL_NO)
SELECT  CHNL_CD,      INAUD_TMP_NO, INAUD_TMP_SEQ, 'I' + SUBSTRING(CONVERT(VARCHAR(8), INAUD_DT,112), 3, 6)  + '-' + FORMAT(@SEQ,'0000')
FROM    INSERTED;
GO

/* SP_INAUD_RGU_MST_LIST | SQL_STORED_PROCEDURE | DB modify_date 2026-08-14 15:35:44.160 */
CREATE OR ALTER PROCEDURE dbo.SP_INAUD_RGU_MST_LIST
      @CHNL_CD VARCHAR(50)
    , @FM_DT   VARCHAR(10)
    , @TO_DT   VARCHAR(10)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @FM_DATE DATE = TRY_CONVERT(DATE, @FM_DT, 23);
    DECLARE @TO_DATE DATE = TRY_CONVERT(DATE, @TO_DT, 23);

    IF @FM_DATE IS NULL
        THROW 51501, 'FM_DT must be YYYY-MM-DD.', 1;

    IF @TO_DATE IS NULL
        THROW 51502, 'TO_DT must be YYYY-MM-DD.', 1;

    IF @FM_DATE > @TO_DATE
        THROW 51503, 'FM_DT cannot be greater than TO_DT.', 1;

    SELECT DISTINCT
           Y.CO_NO
         , Y.CO_NM
      FROM dbo.TB_INAUD_TMP X
         , dbo.TB_CD_CO Y
     WHERE X.CO_CD   = Y.CO_NO
       AND X.CHNL_CD = Y.CHNL_CD
       AND X.CHNL_CD = @CHNL_CD
       AND X.INAUD_DT >= @FM_DATE
       AND X.INAUD_DT < DATEADD(DAY, 1, @TO_DATE)
       AND X.INSP_FLG = 'Y'
       AND NOT EXISTS
       (
           SELECT 1
             FROM dbo.TB_INAUD_DTL Z
            WHERE X.CHNL_CD      = Z.CHNL_CD
              AND X.PUR_ORD_NO   = Z.ORD_NO
              AND X.PUR_ORD_SEQ  = Z.ORD_SEQ
              AND X.ITM_QTY     <= ISNULL(Z.INAUD_QTY, 0)
       );
END;
GO

/* SP_INAUD_RGU_DTL_LIST | SQL_STORED_PROCEDURE | DB modify_date 2026-08-14 15:58:44.987 */
CREATE OR ALTER PROCEDURE dbo.SP_INAUD_RGU_DTL_LIST
      @CHNL_CD VARCHAR(50)
    , @FM_DT   VARCHAR(10)
    , @TO_DT   VARCHAR(10)
    , @CO_CD   VARCHAR(20) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @FM_DATE DATE = TRY_CONVERT(DATE, @FM_DT, 23);
    DECLARE @TO_DATE DATE = TRY_CONVERT(DATE, @TO_DT, 23);

    IF @FM_DATE IS NULL
        THROW 51601, 'FM_DT must be YYYY-MM-DD.', 1;

    IF @TO_DATE IS NULL
        THROW 51602, 'TO_DT must be YYYY-MM-DD.', 1;

    IF @FM_DATE > @TO_DATE
        THROW 51603, 'FM_DT cannot be greater than TO_DT.', 1;

    SELECT ROW_NUMBER() OVER(ORDER BY (SELECT 1)) AS RN  --??

         , CONVERT(VARCHAR(10), X1.PUR_DT, 23) AS PUR_DT  --????

         , (
               X1.PUR_ORD_NO
               + ' / '
               + CONVERT(VARCHAR, X1.PUR_ORD_SEQ)
           ) AS PUR_ORD_NM  --????

         , X.ITM_CD  --??
         , X2.ITM_NM  --??
         , X2.ITM_SZ_NM  --??

         , X.ITM_QTY  --?????

         , X.ITM_QTY
           - ISNULL(
               (
                   SELECT SUM(Y.INAUD_QTY)
                     FROM dbo.TB_INAUD_DTL Y
                    WHERE X.CHNL_CD      = Y.CHNL_CD
                      AND X.PUR_ORD_NO   = Y.ORD_NO
                      AND X.PUR_ORD_SEQ  = Y.ORD_SEQ
                      AND X.INAUD_TMP_NO = Y.PRV_ORD_NO
               ),
               0
           ) AS PUR_RMN_QTY --??

         , X.ITM_QTY
           - ISNULL(
               (
                   SELECT SUM(Y.INAUD_QTY)
                     FROM dbo.TB_INAUD_DTL Y
                    WHERE X.CHNL_CD      = Y.CHNL_CD
                      AND X.PUR_ORD_NO   = Y.ORD_NO
                      AND X.PUR_ORD_SEQ  = Y.ORD_SEQ
                      AND X.INAUD_TMP_NO = Y.PRV_ORD_NO
               ),
               0
           ) AS PUR_IN_QTY

         , dbo.CD_SYS_CLSS_FNC(
               X.CHNL_CD,
               'L-003',
               X2.UOM_CD
           ) AS UOM_NM  --??

         , X1.CO_UT_PRC  --??

         , X1.CO_UT_PRC
           * ISNULL(
               (
                   SELECT SUM(Y.INAUD_QTY)
                     FROM dbo.TB_INAUD_DTL Y
                    WHERE X.CHNL_CD      = Y.CHNL_CD
                      AND X.PUR_ORD_NO   = Y.ORD_NO
                      AND X.PUR_ORD_SEQ  = Y.ORD_SEQ
                      AND X.INAUD_TMP_NO = Y.PRV_ORD_NO
               ),
               0
           ) AS PUR_AMT --??

         , (
               X.INAUD_TMP_NO
               + ' / '
               + CONVERT(VARCHAR, X.INAUD_TMP_SEQ)
           ) AS INAUD_TMP_NM  --?????

         , X.ITM_RMK --?????

         , dbo.PUR_N1ST_GRP_NM_FNC(
               X2.CHNL_CD,
               X2.ITM_GRP_CLSS_CD,
               X2.N1ST_ITM_GRP_CD
           ) AS N1ST_ITM_GRP_NM

         , (
               SELECT CAR_TP_NM
                 FROM dbo.TB_CD_CAR_TP AS T5
                WHERE 1 = 1
                  AND T5.CHNL_CD   = X2.CHNL_CD
                  AND T5.CAR_TP_CD = X2.MTRL_NM_CD
           ) AS MTRL_NM_NM

    --   , X1.SL_RLSE_NO --??????
    --   , X1.SL_CO_CD --??????
    --   , dbo.CD_COMPANY_NM_FNC(@CHNL_CD, X1.SL_CO_CD) AS SL_CO_NM --??????

         , X.INAUD_TMP_NO
         , X.INAUD_TMP_SEQ
         , X1.PUR_ORD_NO
         , X1.PUR_ORD_SEQ

      FROM dbo.TB_INAUD_TMP X

     OUTER APPLY
     (
         SELECT
               T1.PUR_DT
             , T2.CO_UT_PRC
             , T2.PUR_QTY
             , T2.PUR_ORD_NO
             , T2.PUR_ORD_SEQ

    --       , T3.SL_RLSE_NO --??????
    --       , T3.SL_CO_CD --??????

           FROM dbo.TB_PUR_ORD T1

    -- LEFT OUTER JOIN TB_SL_RLSE T3
    --   ON T1.CHNL_CD        = T3.CHNL_CD
    --  AND T1.PUR_SL_RLSE_NO = T3.SL_RLSE_NO  --??????

              , dbo.TB_PUR_ORD_DTL T2

          WHERE T1.CHNL_CD = @CHNL_CD
            AND T1.CHNL_CD = X.CHNL_CD
            AND T1.CHNL_CD = T2.CHNL_CD
            AND T1.PUR_ORD_NO = T2.PUR_ORD_NO
            AND T1.PUR_ORD_NO = X.PUR_ORD_NO
            AND T2.PUR_ORD_SEQ = X.PUR_ORD_SEQ

     ) X1

     OUTER APPLY
     (
         SELECT
               T3.ITM_NM
             , T3.ITM_SZ_NM
             , T3.N1ST_ITM_GRP_CD
             , T3.MTRL_NM_CD
             , T3.CHNL_CD
             , T3.ITM_GRP_CLSS_CD
             , T3.UOM_CD

           FROM dbo.TB_CD_ITM T3

          WHERE T3.CHNL_CD = X.CHNL_CD
            AND T3.ITM_CD  = X.ITM_CD

     ) X2

     WHERE X.CHNL_CD = @CHNL_CD
       AND X.INSP_FLG = 'Y'
       AND X1.PUR_DT >= @FM_DATE
       AND X1.PUR_DT < DATEADD(DAY, 1, @TO_DATE)
       AND
       (
              @CO_CD IS NULL
           OR @CO_CD = ''
           OR X.CO_CD = @CO_CD
       )
       AND X.ITM_QTY >
           (
               SELECT ISNULL(SUM(Y.INAUD_QTY), 0)
                 FROM dbo.TB_INAUD_DTL Y
                WHERE X.CHNL_CD     = Y.CHNL_CD
                  AND X.PUR_ORD_NO  = Y.ORD_NO
                  AND X.PUR_ORD_SEQ = Y.ORD_SEQ
           );
END;
GO

/* SP_INAUD_RGU_INS | SQL_STORED_PROCEDURE | DB modify_date 2026-08-14 16:27:18.570 */
CREATE OR ALTER PROCEDURE dbo.SP_INAUD_RGU_INS
      @CHNL_CD      VARCHAR(50)
    , @INAUD_DT     DATETIME
    , @INAUD_RMK    VARCHAR(500) = NULL
    , @CO_NO        VARCHAR(50)
    , @ORD_TP_CD    VARCHAR(3) = NULL
    , @LOC_CD       VARCHAR(20)
    , @ITM_CD       VARCHAR(50)
    , @INAUD_QTY    NUMERIC(18,5)
    , @ORD_NO       VARCHAR(50)
    , @ORD_SEQ      NUMERIC(5,0)
    , @INAUD_PRC    NUMERIC(18,2) = NULL
    , @INAUD_AMT    NUMERIC(18,2) = NULL
    , @PRV_ORD_NO   VARCHAR(50)
    , @PRV_ORD_SEQ  INT
    , @CRE_USR_ID   VARCHAR(20)
    , @UPD_USR_ID   VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @RTN       INT;
    DECLARE @SEQ_DT    VARCHAR(8);
    DECLARE @INSRL_NO  VARCHAR(15);
    DECLARE @INSRL_SEQ NUMERIC(5,0);

    BEGIN TRY
        BEGIN TRANSACTION;

        SET @SEQ_DT = CONVERT(VARCHAR(8), @INAUD_DT, 112);

        EXEC @RTN = dbo.SP_SYS_SEQ
              @chnlCd = @CHNL_CD
            , @gu     = '1'
            , @dt     = @SEQ_DT;

        IF @RTN IS NULL
            THROW 51801, 'Failed to create INSRL_NO sequence.', 1;

        SET @INSRL_NO =
              'I'
            + SUBSTRING(@SEQ_DT, 3, 6)
            + '-'
            + FORMAT(@RTN, '0000');

        INSERT INTO dbo.TB_INAUD_MAST
        (
              CHNL_CD
            , INSRL_NO
            , INAUD_DT
            , IO_CD
            , INAUD_RMK
            , CRE_USR_ID
            , CRE_DT
            , UPD_USR_ID
            , UPD_DT
            , AREA_CD
            , CO_CD
            , ORD_TP_CD
        )
        VALUES
        (
              @CHNL_CD
            , @INSRL_NO
            , @INAUD_DT
            , 'I'
            , @INAUD_RMK
            , @CRE_USR_ID
            , GETDATE()
            , @UPD_USR_ID
            , GETDATE()
            , '001'
            , @CO_NO
            , @ORD_TP_CD
        );

        SELECT @INSRL_SEQ = ISNULL(MAX(INSRL_SEQ), 0) + 1
          FROM dbo.TB_INAUD_DTL WITH (UPDLOCK, HOLDLOCK)
         WHERE CHNL_CD  = @CHNL_CD
           AND INSRL_NO = @INSRL_NO;

        INSERT INTO dbo.TB_INAUD_DTL
        (
              CHNL_CD
            , INSRL_NO
            , INSRL_SEQ
            , LOC_CD
            , CO_NO
            , INAUD_CD
            , ITM_CD
            , INAUD_QTY
            , ORD_NO
            , ORD_SEQ
            , INAUD_PRC
            , INAUD_AMT
            , INAUD_RMK
            , CRE_USR_ID
            , CRE_DT
            , UPD_USR_ID
            , UPD_DT
            , PRV_ORD_NO
            , PRV_ORD_SEQ
        )
        VALUES
        (
              @CHNL_CD
            , @INSRL_NO
            , @INSRL_SEQ
            , @LOC_CD
            , @CO_NO
            , 'RGU'
            , @ITM_CD
            , @INAUD_QTY
            , @ORD_NO
            , @ORD_SEQ
            , @INAUD_PRC
            , @INAUD_AMT
            , @INAUD_RMK
            , @CRE_USR_ID
            , GETDATE()
            , @UPD_USR_ID
            , GETDATE()
            , @PRV_ORD_NO
            , @PRV_ORD_SEQ
        );

        COMMIT TRANSACTION;

        SELECT
             'OK'        AS RTN_CD
           , N'?? ??' AS RTN_MSG
           , @CHNL_CD     AS CHNL_CD
           , @INSRL_NO    AS INSRL_NO
           , @INSRL_SEQ   AS INSRL_SEQ;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        THROW;
    END CATCH;
END;
GO

/* SP_INAUD_RGU_HIST | SQL_STORED_PROCEDURE | DB modify_date 2026-08-14 16:22:46.180 */
CREATE OR ALTER PROCEDURE dbo.SP_INAUD_RGU_HIST
      @CHNL_CD VARCHAR(50)
    , @FM_DT   VARCHAR(10)
    , @TO_DT   VARCHAR(10)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @FM_DATE DATE = TRY_CONVERT(DATE, @FM_DT, 23);
    DECLARE @TO_DATE DATE = TRY_CONVERT(DATE, @TO_DT, 23);

    IF @FM_DATE IS NULL
        THROW 51701, 'FM_DT must be YYYY-MM-DD.', 1;

    IF @TO_DATE IS NULL
        THROW 51702, 'TO_DT must be YYYY-MM-DD.', 1;

    IF @FM_DATE > @TO_DATE
        THROW 51703, 'FM_DT cannot be greater than TO_DT.', 1;

    SELECT ROW_NUMBER() OVER (
               PARTITION BY T1.CHNL_CD
               ORDER BY T1.ITM_CD, T1.CRE_DT
           ) AS RN --??

         , CONVERT(VARCHAR, T1.CRE_DT, 23) AS CRE_DT --????

         , (
               T1.INSRL_NO
               + ' / '
               + CONVERT(VARCHAR, T1.INSRL_SEQ)
           ) AS INSRL_NM --????

         , dbo.CD_COMPANY_NM_FNC(
               T1.CHNL_CD,
               T1.CO_NO
           ) AS CO_NM --???

         , T1.ITM_CD --??
         , X2.ITM_NM --??
         , X2.ITM_SZ_NM --??
         , X1.PUR_QTY --????
         , X3.ITM_QTY --?????
         , T1.INAUD_QTY --?????
         , X3.ITM_QTY
           - T1.INAUD_QTY AS PUR_RMN_QTY --??

         , dbo.CD_SYS_CLSS_FNC(
               T1.CHNL_CD,
               'L-003',
               X2.UOM_CD
           ) AS UOM_NM --??

         , T1.INAUD_PRC --??
         , T1.INAUD_AMT --??

         , (
               T1.ORD_NO
               + ' / '
               + CONVERT(VARCHAR, T1.ORD_SEQ)
           ) AS PUR_ORD_NM --????/??

         , T1.INAUD_RMK --??

    --   , X1.SL_RLSE_NO --??????
    --   , X1.SL_CO_CD --??????
    --   , dbo.CD_COMPANY_NM_FNC(T1.CHNL_CD, X1.SL_CO_CD) AS SL_CO_NM --??????

         , X2.ITM_GRP_CLSS_CD
         , X2.N1ST_ITM_GRP_CD

         , dbo.PUR_N1ST_GRP_NM_FNC(
               T1.CHNL_CD,
               X2.ITM_GRP_CLSS_CD,
               X2.N1ST_ITM_GRP_CD
           ) AS N1ST_ITM_GRP_NM

         , (
               SELECT CAR_TP_NM
                 FROM dbo.TB_CD_CAR_TP AS T5
                WHERE 1 = 1
                  AND T5.CHNL_CD   = X2.CHNL_CD
                  AND T5.CAR_TP_CD = X2.MTRL_NM_CD
           ) AS MTRL_NM_NM

         , T1.ORD_NO
         , T1.ORD_SEQ
         , T1.INSRL_NO
         , T1.INSRL_SEQ
         , T1.CO_NO

      FROM dbo.TB_INAUD_DTL T1

     OUTER APPLY
     (
         SELECT X.PUR_QTY
              , X.PUR_ORD_NO
              , X.PUR_ORD_SEQ
              , Y.SL_RLSE_NO
              , Y.SL_CO_CD

           FROM dbo.TB_PUR_ORD_DTL X

           LEFT OUTER JOIN dbo.TB_SL_RLSE Y
             ON X.CHNL_CD = Y.CHNL_CD
            AND X.ORD_NO  = Y.SL_RLSE_NO

          WHERE X.CHNL_CD     = T1.CHNL_CD
            AND X.PUR_ORD_NO  = T1.ORD_NO
            AND X.PUR_ORD_SEQ = T1.ORD_SEQ

     ) X1

     OUTER APPLY
     (
         SELECT X.ITM_NM
              , X.ITM_SZ_NM
              , X.ITM_GRP_CLSS_CD
              , X.N1ST_ITM_GRP_CD
              , X.MTRL_NM_CD
              , X.CHNL_CD
              , X.UOM_CD

           FROM dbo.TB_CD_ITM X

          WHERE X.CHNL_CD = T1.CHNL_CD
            AND X.ITM_CD  = T1.ITM_CD

     ) X2

     OUTER APPLY
     (
         SELECT X.GD_QTY
              , X.INSP_FLG
              , X.ITM_QTY

           FROM dbo.TB_INAUD_TMP X

          WHERE 1 = 1
            AND X.CHNL_CD       = T1.CHNL_CD
            AND X.PUR_ORD_NO    = T1.ORD_NO
            AND X.PUR_ORD_SEQ   = T1.ORD_SEQ
            AND X.INAUD_TMP_NO  = T1.PRV_ORD_NO
            AND X.INAUD_TMP_SEQ = T1.PRV_ORD_SEQ

     ) X3

     WHERE 1 = 1
       AND T1.CHNL_CD = @CHNL_CD
       AND T1.CRE_DT >= @FM_DATE
       AND T1.CRE_DT < DATEADD(DAY, 1, @TO_DATE)
       AND T1.INAUD_CD = 'RGU'
       AND T1.ORD_NO IS NOT NULL
       AND X3.INSP_FLG != 'M';
END;
GO

/* Restore the trigger states captured before deployment. */
ENABLE TRIGGER dbo.INS_TB_INAUD_TMP ON dbo.TB_INAUD_TMP;
GO
DISABLE TRIGGER dbo.UPD_TB_INAUD_TMP ON dbo.TB_INAUD_TMP;
GO
ENABLE TRIGGER dbo.DEL_TB_INAUD_TMP ON dbo.TB_INAUD_TMP;
GO

