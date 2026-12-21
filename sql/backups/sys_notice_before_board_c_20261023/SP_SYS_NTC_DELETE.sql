CREATE   PROCEDURE dbo.SP_SYS_NTC_DELETE
(
    @CHNL_CD VARCHAR(50),
    @NTC_NO  INT
)
AS
BEGIN
    SET NOCOUNT ON;

    DELETE FROM TB_SYS_NTC
     WHERE CHNL_CD = @CHNL_CD
       AND NTC_CD  = 'A'      -- 공지사항 고정
       AND NTC_NO  = @NTC_NO
       AND NTC_SEQ = '1';     -- 고정값
END