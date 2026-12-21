
CREATE PROCEDURE dbo.SP_SYS_RQST_LIST
(
    @CHNL_CD VARCHAR(50),
    @NTC_CD  CHAR(1),
    @FM_DT   DATETIME,
    @TO_DT   DATETIME
)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
          ROW_NUMBER() OVER (ORDER BY CRE_DT DESC) AS RN
        , NTC_STS_CD
        , CASE NTC_STS_CD
              WHEN 'R' THEN N'신청접수'
              WHEN 'G' THEN N'진행중'
              WHEN 'E' THEN N'완료'
          END AS NTC_STS_NM
        , TIT_DESC
        , CONVERT(VARCHAR, CRE_DT, 23) AS CRE_DT
        , NTC_NO
    FROM TB_SYS_NTC
    WHERE CHNL_CD = @CHNL_CD
      AND NTC_CD  = @NTC_CD
      AND CRE_DT >= DATEADD(DAY, DATEDIFF(DAY, 0, @FM_DT), 0)
      AND CRE_DT <  DATEADD(DAY, DATEDIFF(DAY, 0, @TO_DT) + 1, 0);
END
