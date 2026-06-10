-- ============================================================
-- ERP PORTAL - SCHEMA CREATION SCRIPT
-- Compatible: SQL Server 2008
-- Author: ERP Architect
-- Description: Creates all core tables for authentication,
--              roles, permissions, audit, and item management
-- ============================================================

USE [NAHSL2526]
GO

SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO

-- ============================================================
-- TABLE: ERP_ROLES
-- Stores user roles (ADMIN, MANAGER, OPERATOR, VIEWER)
-- ============================================================
IF NOT EXISTS (SELECT 1 FROM sys.objects WHERE object_id = OBJECT_ID(N'ERP_ROLES') AND type = 'U')
BEGIN
    CREATE TABLE [dbo].[ERP_ROLES] (
        [ROLE_ID]       INT           NOT NULL IDENTITY(1,1),
        [ROLE_NAME]     VARCHAR(50)   NOT NULL,
        [ROLE_DESC]     VARCHAR(200)  NULL,
        [IS_ACTIVE]     BIT           NOT NULL DEFAULT 1,
        [CREATED_DATE]  DATETIME      NOT NULL DEFAULT GETDATE(),
        CONSTRAINT [PK_ERP_ROLES] PRIMARY KEY CLUSTERED ([ROLE_ID]),
        CONSTRAINT [UQ_ERP_ROLES_NAME] UNIQUE ([ROLE_NAME])
    )
    -- Seed default roles
    INSERT INTO [dbo].[ERP_ROLES] ([ROLE_NAME], [ROLE_DESC]) VALUES
        ('ADMIN',    'Full system access'),
        ('MANAGER',  'Managerial access with reporting'),
        ('OPERATOR', 'Data entry and operations'),
        ('VIEWER',   'Read-only access')
END
GO

-- ============================================================
-- TABLE: ERP_USERS
-- Stores system users with hashed passwords
-- ============================================================
IF NOT EXISTS (SELECT 1 FROM sys.objects WHERE object_id = OBJECT_ID(N'ERP_USERS') AND type = 'U')
BEGIN
    CREATE TABLE [dbo].[ERP_USERS] (
        [USER_ID]           INT           NOT NULL IDENTITY(1,1),
        [USER_NAME]         NVARCHAR(100) NOT NULL,
        [LOGIN_NAME]        VARCHAR(50)   NOT NULL,
        [PASSWORD_HASH]     VARCHAR(256)  NOT NULL,   -- bcrypt hash
        [PASSWORD_SALT]     VARCHAR(64)   NOT NULL,   -- salt stored separately
        [EMAIL]             VARCHAR(150)  NULL,
        [MOBILE]            VARCHAR(20)   NULL,
        [ROLE_ID]           INT           NOT NULL,
        [IS_ACTIVE]         BIT           NOT NULL DEFAULT 1,
        [LAST_LOGIN]        DATETIME      NULL,
        [FAILED_ATTEMPTS]   INT           NOT NULL DEFAULT 0,
        [LOCKED_UNTIL]      DATETIME      NULL,       -- account lockout expiry
        [FORCE_LOGOUT]      BIT           NOT NULL DEFAULT 0,
        [MUST_CHANGE_PWD]   BIT           NOT NULL DEFAULT 0,
        [RESET_TOKEN]       VARCHAR(128)  NULL,
        [RESET_TOKEN_EXP]   DATETIME      NULL,
        [CREATED_DATE]      DATETIME      NOT NULL DEFAULT GETDATE(),
        [CREATED_BY]        INT           NULL,
        [MODIFIED_DATE]     DATETIME      NULL,
        [MODIFIED_BY]       INT           NULL,
        CONSTRAINT [PK_ERP_USERS] PRIMARY KEY CLUSTERED ([USER_ID]),
        CONSTRAINT [UQ_ERP_USERS_LOGIN] UNIQUE ([LOGIN_NAME]),
        CONSTRAINT [FK_ERP_USERS_ROLE] FOREIGN KEY ([ROLE_ID])
            REFERENCES [dbo].[ERP_ROLES]([ROLE_ID])
    )
    -- Create default ADMIN user (password: Admin@123 - MUST CHANGE ON FIRST LOGIN)
    -- Hash generated externally via bcrypt
    INSERT INTO [dbo].[ERP_USERS]
        ([USER_NAME],[LOGIN_NAME],[PASSWORD_HASH],[PASSWORD_SALT],[ROLE_ID],[MUST_CHANGE_PWD])
    VALUES
        ('System Administrator','admin','CHANGE_AFTER_FIRST_RUN','CHANGE_AFTER_FIRST_RUN',1,1)
END
GO

-- ============================================================
-- TABLE: ERP_PERMISSIONS
-- Module-level permissions per role
-- ============================================================
IF NOT EXISTS (SELECT 1 FROM sys.objects WHERE object_id = OBJECT_ID(N'ERP_PERMISSIONS') AND type = 'U')
BEGIN
    CREATE TABLE [dbo].[ERP_PERMISSIONS] (
        [PERM_ID]       INT          NOT NULL IDENTITY(1,1),
        [ROLE_ID]       INT          NOT NULL,
        [MODULE_NAME]   VARCHAR(100) NOT NULL,
        [CAN_ADD]       BIT          NOT NULL DEFAULT 0,
        [CAN_EDIT]      BIT          NOT NULL DEFAULT 0,
        [CAN_DELETE]    BIT          NOT NULL DEFAULT 0,
        [CAN_VIEW]      BIT          NOT NULL DEFAULT 1,
        [CAN_PRINT]     BIT          NOT NULL DEFAULT 0,
        [CAN_EXPORT]    BIT          NOT NULL DEFAULT 0,
        [CREATED_DATE]  DATETIME     NOT NULL DEFAULT GETDATE(),
        CONSTRAINT [PK_ERP_PERMISSIONS] PRIMARY KEY CLUSTERED ([PERM_ID]),
        CONSTRAINT [UQ_PERM_ROLE_MODULE] UNIQUE ([ROLE_ID],[MODULE_NAME]),
        CONSTRAINT [FK_PERM_ROLE] FOREIGN KEY ([ROLE_ID])
            REFERENCES [dbo].[ERP_ROLES]([ROLE_ID])
    )
    -- Seed permissions for ADMIN (full access)
    INSERT INTO [dbo].[ERP_PERMISSIONS]
        ([ROLE_ID],[MODULE_NAME],[CAN_ADD],[CAN_EDIT],[CAN_DELETE],[CAN_VIEW],[CAN_PRINT],[CAN_EXPORT])
    VALUES
        (1,'ITEMS',       1,1,1,1,1,1),
        (1,'CUSTOMERS',   1,1,1,1,1,1),
        (1,'VOUCHERS',    1,1,1,1,1,1),
        (1,'REPORTS',     1,1,1,1,1,1),
        (1,'USERS',       1,1,1,1,1,1),
        (1,'SETTINGS',    1,1,1,1,1,1),
        -- MANAGER permissions
        (2,'ITEMS',       1,1,0,1,1,1),
        (2,'CUSTOMERS',   1,1,0,1,1,1),
        (2,'VOUCHERS',    1,1,0,1,1,1),
        (2,'REPORTS',     0,0,0,1,1,1),
        (2,'USERS',       0,0,0,1,0,0),
        -- OPERATOR permissions
        (3,'ITEMS',       1,1,0,1,1,0),
        (3,'CUSTOMERS',   1,1,0,1,0,0),
        (3,'VOUCHERS',    1,1,0,1,1,0),
        (3,'REPORTS',     0,0,0,1,1,0),
        -- VIEWER permissions
        (4,'ITEMS',       0,0,0,1,1,0),
        (4,'CUSTOMERS',   0,0,0,1,0,0),
        (4,'VOUCHERS',    0,0,0,1,1,0),
        (4,'REPORTS',     0,0,0,1,1,0)
END
GO

-- ============================================================
-- TABLE: ERP_SESSIONS
-- Active user sessions with token-based auth
-- ============================================================
IF NOT EXISTS (SELECT 1 FROM sys.objects WHERE object_id = OBJECT_ID(N'ERP_SESSIONS') AND type = 'U')
BEGIN
    CREATE TABLE [dbo].[ERP_SESSIONS] (
        [SESSION_ID]    VARCHAR(128)  NOT NULL,         -- secure random token
        [USER_ID]       INT           NOT NULL,
        [IP_ADDRESS]    VARCHAR(45)   NOT NULL,         -- IPv4/IPv6
        [USER_AGENT]    NVARCHAR(500) NULL,
        [CREATED_AT]    DATETIME      NOT NULL DEFAULT GETDATE(),
        [EXPIRES_AT]    DATETIME      NOT NULL,
        [LAST_ACTIVITY] DATETIME      NOT NULL DEFAULT GETDATE(),
        [IS_ACTIVE]     BIT           NOT NULL DEFAULT 1,
        CONSTRAINT [PK_ERP_SESSIONS] PRIMARY KEY CLUSTERED ([SESSION_ID]),
        CONSTRAINT [FK_SESSION_USER] FOREIGN KEY ([USER_ID])
            REFERENCES [dbo].[ERP_USERS]([USER_ID])
    )
END
GO

-- ============================================================
-- TABLE: ERP_AUDIT_LOG
-- Immutable audit trail for all actions
-- ============================================================
IF NOT EXISTS (SELECT 1 FROM sys.objects WHERE object_id = OBJECT_ID(N'ERP_AUDIT_LOG') AND type = 'U')
BEGIN
    CREATE TABLE [dbo].[ERP_AUDIT_LOG] (
        [LOG_ID]        BIGINT        NOT NULL IDENTITY(1,1),
        [USER_ID]       INT           NULL,
        [LOGIN_NAME]    VARCHAR(50)   NULL,
        [ACTION]        VARCHAR(100)  NOT NULL,    -- LOGIN/LOGOUT/ADD/EDIT/DELETE/VIEW
        [MODULE]        VARCHAR(100)  NULL,
        [RECORD_ID]     VARCHAR(100)  NULL,        -- PK of affected record
        [OLD_VALUES]    NVARCHAR(MAX) NULL,         -- JSON of old values
        [NEW_VALUES]    NVARCHAR(MAX) NULL,         -- JSON of new values
        [IP_ADDRESS]    VARCHAR(45)   NULL,
        [USER_AGENT]    NVARCHAR(500) NULL,
        [STATUS]        VARCHAR(20)   NOT NULL DEFAULT 'SUCCESS', -- SUCCESS/FAILED
        [ERROR_MSG]     NVARCHAR(500) NULL,
        [LOG_DATE]      DATETIME      NOT NULL DEFAULT GETDATE(),
        CONSTRAINT [PK_ERP_AUDIT_LOG] PRIMARY KEY CLUSTERED ([LOG_ID])
    )
    -- Index for fast user/date queries
    CREATE NONCLUSTERED INDEX [IX_AUDIT_USER_DATE]
        ON [dbo].[ERP_AUDIT_LOG] ([USER_ID], [LOG_DATE] DESC)
    CREATE NONCLUSTERED INDEX [IX_AUDIT_ACTION_DATE]
        ON [dbo].[ERP_AUDIT_LOG] ([ACTION], [LOG_DATE] DESC)
END
GO

-- ============================================================
-- TABLE: ERP_LOGIN_HISTORY
-- Tracks every login attempt (success and failure)
-- ============================================================
IF NOT EXISTS (SELECT 1 FROM sys.objects WHERE object_id = OBJECT_ID(N'ERP_LOGIN_HISTORY') AND type = 'U')
BEGIN
    CREATE TABLE [dbo].[ERP_LOGIN_HISTORY] (
        [HIST_ID]       BIGINT       NOT NULL IDENTITY(1,1),
        [LOGIN_NAME]    VARCHAR(50)  NOT NULL,
        [USER_ID]       INT          NULL,
        [IP_ADDRESS]    VARCHAR(45)  NOT NULL,
        [USER_AGENT]    NVARCHAR(500) NULL,
        [STATUS]        VARCHAR(20)  NOT NULL,   -- SUCCESS/FAILED/LOCKED
        [FAIL_REASON]   VARCHAR(200) NULL,
        [LOGIN_TIME]    DATETIME     NOT NULL DEFAULT GETDATE(),
        CONSTRAINT [PK_LOGIN_HISTORY] PRIMARY KEY CLUSTERED ([HIST_ID])
    )
    CREATE NONCLUSTERED INDEX [IX_LOGIN_HIST_USER]
        ON [dbo].[ERP_LOGIN_HISTORY] ([LOGIN_NAME], [LOGIN_TIME] DESC)
END
GO

PRINT 'Core auth tables created successfully.'
GO