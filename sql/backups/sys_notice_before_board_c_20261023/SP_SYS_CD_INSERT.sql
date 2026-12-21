
CREATE PROCEDURE dbo.SP_SYS_CD_INSERT
(
    @CLSS_TP_CD    VARCHAR(50),
    @CLSS_TP_NM    VARCHAR(200),
    @SYS_FLG       VARCHAR(10),
    @SYS_AREA_CD   VARCHAR(50),
    @CLSS_CD_DESC  VARCHAR(500),
    @DELT_FLG      CHAR(1),
    @USR_ID        VARCHAR(50),
    @CHNL_CD       VARCHAR(50)
)
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS
    (
        SELECT 1
          FROM dbo.TB_SYS_CD
         WHERE CHNL_CD = @CHNL_CD
           AND CLSS_TP_CD = @CLSS_TP_CD
    )
    BEGIN
        RAISERROR(N'이미 등록된 코드입니다.', 16, 1);
        RETURN;
    END;

    INSERT INTO TB_SYS_CD
    (
        CLSS_TP_CD,
        CLSS_TP_NM,
        SYS_FLG,
        SYS_AREA_CD,
        CLSS_CD_DESC,
        DELT_FLG,
        CRE_USR_ID,
        CRE_DT,
        UPD_USR_ID,
        UPD_DT,
        CHNL_CD
    )
    VALUES
    (
        @CLSS_TP_CD,
        @CLSS_TP_NM,
        @SYS_FLG,
        @SYS_AREA_CD,
        @CLSS_CD_DESC,
        @DELT_FLG,
        @USR_ID,
        GETDATE(),
        @USR_ID,
        GETDATE(),
        @CHNL_CD
    );
END
