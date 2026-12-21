CREATE PROCEDURE dbo.SP_SYS_USR_UPDATE
(
    @USR_ID            VARCHAR(50),
    @USR_PWD           VARCHAR(200),
    @USR_N1ST_NM       VARCHAR(100),
    @USR_LST_NM        VARCHAR(100),
    @GRP_ID            VARCHAR(50),
    @PHN_NO            VARCHAR(50),
    @CELL_PHN_NO       VARCHAR(50),
    @EML_ID            VARCHAR(200),
    @ADDR              VARCHAR(300),
    @DTL_ADDR          VARCHAR(300),
    @DELT_FLG          CHAR(1),
    @EMPE_NO           VARCHAR(50),
    @RESDNT_RGST_NO    VARCHAR(50),
    @OFC_PSN_CD        VARCHAR(20),
    @JOIN_CO_DT        DATETIME,
    @RESGN_CO_DT       DATETIME,
    @LAST_ORD_NO       INT,
    @USR_IMG           VARBINARY(MAX),
    @SGN_NM            VARCHAR(200),
    @TM_PAY_FLG        CHAR(1),
    @TM_PAY_AMT        DECIMAL(18,2),
    @EMP_LOC_CD        VARCHAR(20),
    @LOGIN_USR_ID      VARCHAR(50),
    @CHNL_CD           VARCHAR(50)
)
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE TB_SYS_USR
       SET USR_PWD         = @USR_PWD,
           USR_N1ST_NM     = @USR_N1ST_NM,
           USR_LST_NM      = @USR_LST_NM,
           GRP_ID          = @GRP_ID,
           PHN_NO          = @PHN_NO,
           CELL_PHN_NO     = @CELL_PHN_NO,
           EML_ID          = @EML_ID,
           ADDR            = @ADDR,
           DTL_ADDR        = @DTL_ADDR,
           DELT_FLG        = @DELT_FLG,
           EMPE_NO         = @EMPE_NO,
           RESDNT_RGST_NO  = @RESDNT_RGST_NO,
           OFC_PSN_CD      = @OFC_PSN_CD,
           JOIN_CO_DT      = @JOIN_CO_DT,
           RESGN_CO_DT     = @RESGN_CO_DT,
           LAST_ORD_NO     = @LAST_ORD_NO,
           USR_IMG         = ISNULL(@USR_IMG, USR_IMG),
           UPD_USR_ID      = @LOGIN_USR_ID,
           UPD_DT          = GETDATE(),
           SGN_NM          = @SGN_NM,
           TM_PAY_FLG      = @TM_PAY_FLG,
           TM_PAY_AMT      = @TM_PAY_AMT,
           EMP_LOC_CD      = @EMP_LOC_CD
     WHERE CHNL_CD = @CHNL_CD
       AND USR_ID  = @USR_ID;

    IF @@ROWCOUNT = 0
    BEGIN
        RAISERROR('수정할 사용자를 찾을 수 없습니다.', 16, 1);
        RETURN;
    END
END