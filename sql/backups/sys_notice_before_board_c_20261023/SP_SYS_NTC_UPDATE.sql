CREATE   PROCEDURE dbo.SP_SYS_NTC_UPDATE
(
    @CHNL_CD     VARCHAR(50),
    @NTC_NO      INT,
    @TIT_DESC    VARCHAR(200),
    @SUBJ_DESC   TEXT,
    @UPD_USR_ID  VARCHAR(50)
)
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE TB_SYS_NTC
       SET TIT_DESC   = @TIT_DESC      -- 공지사항 제목
         , SUBJ_DESC  = @SUBJ_DESC     -- 공지사항 내용
         , UPD_USR_ID = @UPD_USR_ID    -- 수정자
         , UPD_DT     = GETDATE()      -- 수정일
     WHERE CHNL_CD = @CHNL_CD
       AND NTC_NO  = @NTC_NO
       AND NTC_SEQ = '1';              -- 고정값
END