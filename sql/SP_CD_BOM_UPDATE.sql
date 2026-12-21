ALTER PROCEDURE dbo.SP_CD_BOM_UPDATE
(
      @CHNL_CD      VARCHAR(50)
    , @ASSY_CD      VARCHAR(50)
    , @CMPO_CD      VARCHAR(50)
    , @ASSY_SEQ     INT
    , @ROUT_CD      VARCHAR(50)
    , @INP_QTY      DECIMAL(18,4)
    , @TOR_VAL      DECIMAL(18,4)
    , @BOM_DESC     VARCHAR(500)
    , @LOC_RMK      VARCHAR(500)
    , @EQ_NO        VARCHAR(50)
    , @LOSS_RT      DECIMAL(10,4)
    , @MSEQ         INT
    , @SEQ          INT
    , @UPSEQ        INT
    , @CMPO_SEQ     INT
    , @USE_ST_DT    DATE
    , @USE_END_DT   DATE
    , @LOGIN_USR_ID VARCHAR(50)
    , @NEW_CMPO_CD  VARCHAR(50) = NULL
)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @START_TRAN_COUNT INT = @@TRANCOUNT;
    DECLARE @TARGET_COUNT INT;
    IF @START_TRAN_COUNT = 0 BEGIN TRANSACTION;
    ELSE SAVE TRANSACTION BomUpdateSave;

    BEGIN TRY
        SELECT @TARGET_COUNT = COUNT(*)
          FROM dbo.TB_PROD_BOM WITH (UPDLOCK, HOLDLOCK)
         WHERE CHNL_CD = @CHNL_CD
           AND ASSY_CD = @ASSY_CD
           AND CMPO_CD = @CMPO_CD
           AND ASSY_SEQ = @ASSY_SEQ;

        IF @TARGET_COUNT = 0
        BEGIN
            IF @START_TRAN_COUNT = 0 ROLLBACK TRANSACTION;
            ELSE ROLLBACK TRANSACTION BomUpdateSave;
            SELECT -1 AS RESULT, '존재하지 않는 BOM입니다.' AS MESSAGE;
            RETURN;
        END;
        IF @TARGET_COUNT <> 1
            THROW 50001, 'BOM target must identify exactly one row.', 1;

        IF @NEW_CMPO_CD IS NOT NULL
        BEGIN
            IF LEN(LTRIM(RTRIM(REPLACE(REPLACE(REPLACE(@NEW_CMPO_CD,
                CHAR(9), ''), CHAR(10), ''), CHAR(13), '')))) = 0
                THROW 50002, 'New component code must not be blank.', 1;
            IF @NEW_CMPO_CD <> @CMPO_CD
            BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM dbo.TB_CD_ITM WITH (HOLDLOCK)
                     WHERE CHNL_CD = @CHNL_CD AND ITM_CD = @NEW_CMPO_CD
                       AND ISNULL(DELT_FLG, 'N') <> 'Y'
                )
                    THROW 50003, 'New component does not exist or is inactive.', 1;
            END;
        END;

        -- Actual PK: CHNL_CD, CMPO_CD, ROUT_ITM_CD, ASSY_CD.
        -- Use the post-update route expression; ASSY_SEQ is not part of the PK.
        IF EXISTS (
            SELECT 1 FROM dbo.TB_PROD_BOM WITH (UPDLOCK, HOLDLOCK)
             WHERE CHNL_CD = @CHNL_CD
               AND ASSY_CD = @ASSY_CD
               AND CMPO_CD = ISNULL(@NEW_CMPO_CD, @CMPO_CD)
               AND ROUT_ITM_CD = @ROUT_CD + '-' + @ASSY_CD
               AND NOT (CMPO_CD = @CMPO_CD AND ASSY_SEQ = @ASSY_SEQ)
        )
            THROW 50004, 'BOM key already exists.', 1;

    UPDATE TB_PROD_BOM
       SET CMPO_CD     = ISNULL(@NEW_CMPO_CD, @CMPO_CD)
         , ROUT_CD     = @ROUT_CD
         , INP_QTY     = @INP_QTY
         , TOR_VAL     = @TOR_VAL
         , BOM_DESC    = @BOM_DESC
         , LOC_RMK     = @LOC_RMK
         , EQ_NO       = @EQ_NO
         , LOSS_RT     = @LOSS_RT
         , MSEQ        = @MSEQ
         , SEQ         = @SEQ
         , UPSEQ       = @UPSEQ
         , CMPO_SEQ    = @CMPO_SEQ
         , USE_ST_DT   = @USE_ST_DT
         , USE_END_DT  = @USE_END_DT
         , ROUT_ITM_CD = @ROUT_CD + '-' + @ASSY_CD
         , UPD_USR_ID  = @LOGIN_USR_ID
         , UPD_DT      = GETDATE()
     WHERE CHNL_CD = @CHNL_CD
       AND ASSY_CD = @ASSY_CD
       AND CMPO_CD = @CMPO_CD
       AND ASSY_SEQ = @ASSY_SEQ;

        IF @@ROWCOUNT <> 1
            THROW 50005, 'BOM update must affect exactly one row.', 1;
        IF @START_TRAN_COUNT = 0 COMMIT TRANSACTION;
        SELECT 1 AS RESULT, 'BOM이 수정되었습니다.' AS MESSAGE;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0
        BEGIN
            IF @START_TRAN_COUNT = 0 ROLLBACK TRANSACTION;
            ELSE IF XACT_STATE() = 1 ROLLBACK TRANSACTION BomUpdateSave;
        END;
        THROW;
    END CATCH;
END
