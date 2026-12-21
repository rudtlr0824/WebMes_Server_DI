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
)
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (
        SELECT 1 FROM TB_PROD_BOM
        WHERE CHNL_CD = @CHNL_CD
          AND ASSY_CD = @ASSY_CD
          AND CMPO_CD = @CMPO_CD
          AND ASSY_SEQ = @ASSY_SEQ
    )
    BEGIN
        SELECT -1 AS RESULT, '존재하지 않는 BOM입니다.' AS MESSAGE;
        RETURN;
    END

    UPDATE TB_PROD_BOM
       SET ROUT_CD     = @ROUT_CD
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

    SELECT 1 AS RESULT, 'BOM이 수정되었습니다.' AS MESSAGE;

END