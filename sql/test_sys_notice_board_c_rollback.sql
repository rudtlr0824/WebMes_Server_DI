/* Explicit opt-in rollback integration test; default is no write.
   Run AFTER applying the reviewed eight procedures, in an approved test clone first.
   Default is no write. Set @APPROVED_ROLLBACK_TEST=1 only after separate approval.
   ROLLBACK removes test rows but DOES NOT restore consumed IDENTITY values.
   No DBCC reseed, compensating DELETE, or modification of existing rows is used.
   The collision fixture requires IDENTITY_INSERT permission on this session.
*/
USE [KSTD];
GO
SET NOCOUNT ON;
SET XACT_ABORT ON;

DECLARE @APPROVED_ROLLBACK_TEST BIT = 0;
IF @APPROVED_ROLLBACK_TEST <> 1
BEGIN
    PRINT 'No writes. Review the procedure definitions, triggers and identity side effect before approval.';
    RETURN;
END;
IF DB_NAME() <> 'KSTD' OR @@TRANCOUNT <> 0
    THROW 51000, 'Expected KSTD and a fresh dedicated session.', 1;
IF EXISTS (SELECT 1 FROM sys.triggers WHERE parent_id=OBJECT_ID('dbo.TB_SYS_NTC') AND is_disabled=0)
    THROW 51000, 'Active trigger: review effects before testing.', 1;
IF NOT EXISTS (SELECT 1 FROM sys.parameters WHERE object_id=OBJECT_ID('dbo.SP_SYS_NTC_UPDATE')
               AND name='@NTC_CD')
    THROW 51000, 'Apply reviewed procedures first.', 1;
IF NOT EXISTS (SELECT 1 FROM sys.parameters WHERE object_id=OBJECT_ID('dbo.SP_SYS_NTC_UPDATE')
               AND name='@SUBJ_DESC' AND TYPE_NAME(user_type_id)='nvarchar')
    THROW 51000, 'Reviewed Unicode update signature is missing.', 1;
IF OBJECT_DEFINITION(OBJECT_ID('dbo.SP_SYS_NTC_LIST')) NOT LIKE '%@FM_DT IS NULL OR%'
    THROW 51000, 'Reviewed open date boundaries are missing.', 1;

DECLARE @channel VARCHAR(50)='C250915-SY';
-- Use an existing approved user so detail/API author mapping can be verified.
IF NOT EXISTS (SELECT 1 FROM dbo.TB_SYS_USR WHERE CHNL_CD=@channel AND USR_ID='SY')
    THROW 51000, 'Test user SY is missing; choose an approved existing user consistently before running.', 1;
DECLARE @wrong_channel VARCHAR(50)='__NOTICE_REVIEW_OTHER__';
DECLARE @marker VARCHAR(60)='NOTICE_REVIEW_'+REPLACE(CONVERT(VARCHAR(36),NEWID()),'-','');
DECLARE @a INT, @c INT, @code VARCHAR(1), @no INT;
DECLARE @title NVARCHAR(200)=N'한글 제목 검증';
DECLARE @body NVARCHAR(MAX)=REPLICATE(CAST(N'한글 본문 가나다 ' AS NVARCHAR(MAX)),600);
DECLARE @affected TABLE (AFFECTED_ROWS INT);
DECLARE @download TABLE (FILE_NM VARCHAR(500), NTC_FILE VARBINARY(MAX));
DECLARE @detail TABLE (CRE_USR_NM VARCHAR(200), CRE_DT VARCHAR(30), UPD_DT VARCHAR(30),
                       SUBJ_DESC NVARCHAR(MAX), FILE_NM VARCHAR(500), HAS_FILE INT);
DECLARE @list TABLE (RN BIGINT, TIT_DESC VARCHAR(100), CRE_DT VARCHAR(30), NTC_NO INT);
DECLARE @identity_insert_on BIT=0;
IF EXISTS (SELECT 1 FROM dbo.TB_SYS_NTC WHERE TIT_DESC LIKE @marker+'%')
    THROW 51000, 'Unexpected marker collision.', 1;

BEGIN TRY
    BEGIN TRANSACTION;

    -- Omitted type must still create A. Both normal registration paths consume identity.
    EXEC dbo.SP_SYS_NTC_INSERT @CHNL_CD=@channel, @TIT_DESC=@marker,
         @SUBJ_DESC=@body, @FILE_NM=N'', @NTC_FILE=NULL, @LOGIN_USR_ID='SY';
    SELECT @a=NTC_NO FROM dbo.TB_SYS_NTC WHERE CHNL_CD=@channel AND NTC_CD='A'
      AND NTC_SEQ=1 AND TIT_DESC=@marker;
    EXEC dbo.SP_SYS_NTC_INSERT @CHNL_CD=@channel, @TIT_DESC=@marker,
         @SUBJ_DESC=@body, @FILE_NM=N'', @NTC_FILE=NULL, @LOGIN_USR_ID='SY', @NTC_CD='C';
    SELECT @c=NTC_NO FROM dbo.TB_SYS_NTC WHERE CHNL_CD=@channel AND NTC_CD='C'
      AND NTC_SEQ=1 AND TIT_DESC=@marker;
    IF @a IS NULL OR @c IS NULL OR @a=@c
        THROW 51000, 'A/C registration failed.', 1;
    IF (SELECT COUNT(*) FROM dbo.TB_SYS_NTC WHERE NTC_NO IN (@a,@c))<>2
        THROW 51000, 'Allocated number has existing rows; abort collision fixture.', 1;

    -- Only newly created A number is reused. Never reseed identity.
    SET IDENTITY_INSERT dbo.TB_SYS_NTC ON;
    SET @identity_insert_on=1;
    INSERT dbo.TB_SYS_NTC (CHNL_CD,NTC_CD,NTC_NO,NTC_SEQ,TIT_DESC,SUBJ_DESC,CRE_USR_ID,CRE_DT,UPD_USR_ID,UPD_DT)
    VALUES (@channel,'B',@a,1,@marker,'B_SENTINEL','SY',GETDATE(),'SY',GETDATE()),
           (@channel,'C',@a,1,@marker,'C_SENTINEL','SY',GETDATE(),'SY',GETDATE()),
           (@channel,'A',@a,2,@marker,'SEQ2_SENTINEL','SY',GETDATE(),'SY',GETDATE());
    SET IDENTITY_INSERT dbo.TB_SYS_NTC OFF;
    SET @identity_insert_on=0;

    -- Exact-type updates on a colliding number; non-target sentinel must survive.
    INSERT @affected EXEC dbo.SP_SYS_NTC_UPDATE @CHNL_CD=@channel,@NTC_NO=@a,
         @TIT_DESC=@title,@SUBJ_DESC=@body,@UPD_USR_ID='SY',@NTC_CD='A';
    IF (SELECT COUNT(*) FROM @affected WHERE AFFECTED_ROWS=1)<>1
        THROW 51000, 'Expected exactly one updated A row.', 1;
    DELETE FROM @affected;
    IF NOT EXISTS (SELECT 1 FROM dbo.TB_SYS_NTC WHERE CHNL_CD=@channel AND NTC_NO=@a
                    AND NTC_CD='C' AND NTC_SEQ=1 AND CONVERT(VARCHAR(MAX),SUBJ_DESC)='C_SENTINEL')
        THROW 51000, 'A update touched the C sentinel.', 1;
    INSERT @affected EXEC dbo.SP_SYS_NTC_UPDATE @CHNL_CD=@channel,@NTC_NO=@a,
         @TIT_DESC=@title,@SUBJ_DESC=@body,@UPD_USR_ID='SY',@NTC_CD='C';
    IF (SELECT COUNT(*) FROM @affected WHERE AFFECTED_ROWS=1)<>1
        THROW 51000, 'Expected exactly one updated C row.', 1;
    DELETE FROM @affected;
    IF (SELECT COUNT(*) FROM dbo.TB_SYS_NTC WHERE CHNL_CD=@channel AND NTC_NO=@a AND NTC_SEQ=1
         AND NTC_CD IN ('A','C') AND CONVERT(NVARCHAR(MAX),TIT_DESC)=@title
         AND CONVERT(NVARCHAR(MAX),SUBJ_DESC)=@body)<>2
        THROW 51000, 'Korean title/body roundtrip failed.', 1;

    -- Exercise C registration's own row as well as the colliding A/C rows.
    DECLARE targets CURSOR LOCAL FAST_FORWARD FOR
        SELECT 'A',@a UNION ALL SELECT 'C',@a UNION ALL SELECT 'C',@c;
    OPEN targets;
    FETCH NEXT FROM targets INTO @code,@no;
    WHILE @@FETCH_STATUS=0
    BEGIN
        INSERT @detail EXEC dbo.SP_SYS_NTC_DETAIL @CHNL_CD=@channel,@NTC_NO=@no,@NTC_CD=@code;
        IF (SELECT COUNT(*) FROM @detail)<>1
            THROW 51000, 'Expected one detail row.', 1;
        DELETE FROM @detail;
        -- Upload and replace, then download and remove the attachment.
        INSERT @affected EXEC dbo.SP_SYS_NTC_FILE_UPDATE @CHNL_CD=@channel,@NTC_CD=@code,
             @NTC_NO=@no,@NTC_SEQ=1,@FILE_NM='first.txt',@NTC_FILE=0x0102,@UPD_USR_ID='SY';
        INSERT @affected EXEC dbo.SP_SYS_NTC_FILE_UPDATE @CHNL_CD=@channel,@NTC_CD=@code,
             @NTC_NO=@no,@NTC_SEQ=1,@FILE_NM='replace.txt',@NTC_FILE=0x030405,@UPD_USR_ID='SY';
        IF (SELECT COUNT(*) FROM @affected WHERE AFFECTED_ROWS=1)<>2
            THROW 51000, 'Attachment upload/replace failed.', 1;
        DELETE FROM @affected;
        INSERT @download EXEC dbo.SP_SYS_NTC_FILE_DOWNLOAD @CHNL_CD=@channel,@NTC_CD=@code,
             @NTC_NO=@no,@NTC_SEQ=1;
        IF (SELECT COUNT(*) FROM @download WHERE FILE_NM='replace.txt' AND NTC_FILE=0x030405)<>1
            THROW 51000, 'Attachment download mismatch.', 1;
        DELETE FROM @download;
        INSERT @affected EXEC dbo.SP_SYS_NTC_FILE_DELETE @CHNL_CD=@channel,@NTC_CD=@code,
             @NTC_NO=@no,@NTC_SEQ=1,@UPD_USR_ID='SY';
        IF (SELECT COUNT(*) FROM @affected WHERE AFFECTED_ROWS=1)<>1
            THROW 51000, 'Attachment delete failed.', 1;
        DELETE FROM @affected;
        IF EXISTS (SELECT 1 FROM dbo.TB_SYS_NTC WHERE CHNL_CD=@channel AND NTC_CD=@code
                   AND NTC_NO=@no AND NTC_SEQ=1 AND NTC_FILE IS NOT NULL)
            THROW 51000, 'Attachment remains.', 1;
        FETCH NEXT FROM targets INTO @code,@no;
    END;
    CLOSE targets;
    DEALLOCATE targets;

    -- All-period list includes current test rows without crossing types.
    INSERT @list EXEC dbo.SP_SYS_NTC_LIST @CHNL_CD=@channel,@NTC_CD='C',@FM_DT=NULL,@TO_DT=NULL;
    IF NOT EXISTS (SELECT 1 FROM @list WHERE NTC_NO=@c)
        THROW 51000, 'No-date C list missed the inserted post.', 1;
    IF EXISTS (SELECT 1 FROM @list l WHERE NOT EXISTS (SELECT 1 FROM dbo.TB_SYS_NTC n
                WHERE n.CHNL_CD=@channel AND n.NTC_CD='C' AND n.NTC_NO=l.NTC_NO))
        THROW 51000, 'C list included another type/channel.', 1;

    -- Wrong channel cannot mutate the newly allocated number.
    INSERT @affected EXEC dbo.SP_SYS_NTC_UPDATE @CHNL_CD=@wrong_channel,@NTC_NO=@a,
         @TIT_DESC=@title,@SUBJ_DESC=@body,@UPD_USR_ID='SY',@NTC_CD='A';
    INSERT @affected EXEC dbo.SP_SYS_NTC_DELETE @CHNL_CD=@wrong_channel,@NTC_NO=@a,@NTC_CD='C';
    INSERT @affected EXEC dbo.SP_SYS_NTC_FILE_UPDATE @CHNL_CD=@wrong_channel,@NTC_CD='A',
         @NTC_NO=@a,@NTC_SEQ=1,@FILE_NM='wrong.txt',@NTC_FILE=0x09,@UPD_USR_ID='SY';
    IF EXISTS (SELECT 1 FROM @affected WHERE AFFECTED_ROWS<>0)
        THROW 51000, 'Wrong channel affected a row.', 1;
    DELETE FROM @affected;
    INSERT @detail EXEC dbo.SP_SYS_NTC_DETAIL @CHNL_CD=@wrong_channel,@NTC_NO=@a,@NTC_CD='A';
    IF EXISTS (SELECT 1 FROM @detail)
        THROW 51000, 'Wrong channel returned detail.', 1;
    INSERT @download EXEC dbo.SP_SYS_NTC_FILE_DOWNLOAD @CHNL_CD=@wrong_channel,@NTC_CD='C',
         @NTC_NO=@a,@NTC_SEQ=1;
    IF EXISTS (SELECT 1 FROM @download)
        THROW 51000, 'Wrong channel returned attachment.', 1;
    INSERT @affected EXEC dbo.SP_SYS_NTC_FILE_DELETE @CHNL_CD=@wrong_channel,@NTC_CD='A',
         @NTC_NO=@a,@NTC_SEQ=1,@UPD_USR_ID='SY';
    IF EXISTS (SELECT 1 FROM @affected WHERE AFFECTED_ROWS<>0)
        THROW 51000, 'Wrong channel deleted attachment.', 1;
    DELETE FROM @affected;

    INSERT @affected EXEC dbo.SP_SYS_NTC_DELETE @CHNL_CD=@channel,@NTC_NO=@a,@NTC_CD='A';
    IF NOT EXISTS (SELECT 1 FROM dbo.TB_SYS_NTC WHERE CHNL_CD=@channel AND NTC_NO=@a AND NTC_CD='C' AND NTC_SEQ=1)
        THROW 51000, 'A delete removed C collision row.', 1;
    INSERT @affected EXEC dbo.SP_SYS_NTC_DELETE @CHNL_CD=@channel,@NTC_NO=@a,@NTC_CD='C';
    INSERT @affected EXEC dbo.SP_SYS_NTC_DELETE @CHNL_CD=@channel,@NTC_NO=@c,@NTC_CD='C';
    IF (SELECT COUNT(*) FROM @affected WHERE AFFECTED_ROWS=1)<>3
        THROW 51000, 'A/C deletion failed.', 1;
    IF NOT EXISTS (SELECT 1 FROM dbo.TB_SYS_NTC WHERE CHNL_CD=@channel AND NTC_NO=@a
                   AND NTC_CD='B' AND NTC_SEQ=1 AND CONVERT(VARCHAR(MAX),SUBJ_DESC)='B_SENTINEL' AND NTC_FILE IS NULL)
        THROW 51000, 'B sentinel changed.', 1;
    IF NOT EXISTS (SELECT 1 FROM dbo.TB_SYS_NTC WHERE CHNL_CD=@channel AND NTC_NO=@a
                   AND NTC_CD='A' AND NTC_SEQ=2 AND CONVERT(VARCHAR(MAX),SUBJ_DESC)='SEQ2_SENTINEL')
        THROW 51000, 'Sequence-2 sentinel changed.', 1;
    IF @@TRANCOUNT<>1 OR XACT_STATE()<>1
        THROW 51000, 'Outer transaction is not intact.', 1;
    ROLLBACK TRANSACTION;
    IF EXISTS (SELECT 1 FROM dbo.TB_SYS_NTC WHERE NTC_NO IN (@a,@c))
        THROW 51000, 'Unexpected rows after rollback; inspect using a separate connection.', 1;
    SELECT 'ROLLBACK_OK' AS result, @a AS a_number, @c AS c_number, @marker AS marker;
END TRY
BEGIN CATCH
    IF XACT_STATE()<>0 ROLLBACK TRANSACTION;
    IF @identity_insert_on=1 SET IDENTITY_INSERT dbo.TB_SYS_NTC OFF;
    THROW;
END CATCH;
-- Record a_number/c_number and verify zero rows using a second connection.
-- SELECT * FROM dbo.TB_SYS_NTC WHERE NTC_NO IN (<a_number>,<c_number>);
