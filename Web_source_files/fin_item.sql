USE [NSDS2626]
GO

/****** Object:  Table [dbo].[FIN_ITEM]    Script Date: 06/10/2026 18:13:27 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

CREATE TABLE [dbo].[FIN_ITEM](
	[ITEM_ID] [float] NOT NULL,
	[ITEM_TITLE] [nvarchar](100) NULL,
	[ITEM_SHORT] [nvarchar](20) NULL,
	[AC_LEVEL] [smallint] NULL,
	[ED_STATUS] [smallint] NULL,
	[ITEM_OEM] [nvarchar](20) NULL,
	[manualid] [money] NULL,
	[barcodeid] [nvarchar](50) NULL,
	[UOM_ID] [smallint] NULL,
	[COUNTRY_ID] [smallint] NULL,
	[TNOT] [int] NULL,
	[OQTY] [money] NULL,
	[OAMT] [money] NULL,
	[CQTY] [money] NULL,
	[CAMT] [money] NULL,
	[avg_cost] [money] NULL,
	[Mr_Cost] [money] NULL,
	[ITEM_NATURE] [smallint] NULL,
	[MIN_LEVEL] [float] NULL,
	[MAX_LEVEL] [float] NULL,
	[RO_QTY] [float] NULL,
	[CRITICAL_LEVEL] [float] NULL,
	[VISACARD_RATE] [money] NULL,
	[SALES_RATE] [money] NULL,
	[COST_RATE] [money] NULL,
	[DISC_P1] [money] NULL,
	[DISC_P2] [money] NULL,
	[DISC_P3] [money] NULL,
	[DISC_P4] [money] NULL,
	[GL_SALES_ID] [int] NULL,
	[GL_PUR_ID] [int] NULL,
	[GL_CONS_ID] [int] NULL,
	[GL_DISC_ID] [int] NULL,
	[GL_STAX_ID] [int] NULL,
	[STAX_REG] [money] NULL,
	[STAX_UNREG] [money] NULL,
	[REMARKS] [nvarchar](50) NULL,
	[cprocess_id] [int] NULL,
	[qtycdebit] [money] NULL,
	[qtyccredit] [money] NULL,
	[amtcdebit] [money] NULL,
	[amtccredit] [money] NULL,
	[QTYTCBAL] [money] NULL,
	[amttcbal] [money] NULL,
	[qtynetbal] [money] NULL,
	[amtnetbal] [money] NULL,
	[qtynetclosing] [money] NULL,
	[amtnetclosing] [money] NULL,
	[co_id] [smallint] NULL,
	[OQTY1] [money] NULL,
	[OAMT1] [money] NULL,
	[CQTY1] [money] NULL,
	[CAMT1] [money] NULL,
	[TNOT1] [smallint] NULL,
	[MIN_LEVEL1] [float] NULL,
	[MAX_LEVEL1] [float] NULL,
	[RO_QTY1] [float] NULL,
	[CRITICAL_LEVEL1] [float] NULL,
	[BARCODEID_WS] [nvarchar](50) NULL,
 CONSTRAINT [PK_FIN_ITEM] PRIMARY KEY CLUSTERED 
(
	[ITEM_ID] ASC
)WITH (PAD_INDEX  = OFF, STATISTICS_NORECOMPUTE  = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS  = ON, ALLOW_PAGE_LOCKS  = ON) ON [PRIMARY]
) ON [PRIMARY]

GO

EXEC sys.sp_addextendedproperty @name=N'MS_Description', @value=N'MRP' , @level0type=N'SCHEMA',@level0name=N'dbo', @level1type=N'TABLE',@level1name=N'FIN_ITEM', @level2type=N'COLUMN',@level2name=N'DISC_P1'
GO

EXEC sys.sp_addextendedproperty @name=N'MS_Description', @value=N'Whole sale rate' , @level0type=N'SCHEMA',@level0name=N'dbo', @level1type=N'TABLE',@level1name=N'FIN_ITEM', @level2type=N'COLUMN',@level2name=N'DISC_P4'
GO

EXEC sys.sp_addextendedproperty @name=N'MS_Description', @value=N'Sales tax price with out GST' , @level0type=N'SCHEMA',@level0name=N'dbo', @level1type=N'TABLE',@level1name=N'FIN_ITEM', @level2type=N'COLUMN',@level2name=N'OQTY1'
GO

EXEC sys.sp_addextendedproperty @name=N'MS_Description', @value=N'Sales Tax Rate Amt' , @level0type=N'SCHEMA',@level0name=N'dbo', @level1type=N'TABLE',@level1name=N'FIN_ITEM', @level2type=N'COLUMN',@level2name=N'OAMT1'
GO

EXEC sys.sp_addextendedproperty @name=N'MS_Description', @value=N'TP_RATE' , @level0type=N'SCHEMA',@level0name=N'dbo', @level1type=N'TABLE',@level1name=N'FIN_ITEM', @level2type=N'COLUMN',@level2name=N'CQTY1'
GO

EXEC sys.sp_addextendedproperty @name=N'MS_Description', @value=N'Cost Amt with out GST' , @level0type=N'SCHEMA',@level0name=N'dbo', @level1type=N'TABLE',@level1name=N'FIN_ITEM', @level2type=N'COLUMN',@level2name=N'CAMT1'
GO

EXEC sys.sp_addextendedproperty @name=N'MS_Description', @value=N'SC Disc Per' , @level0type=N'SCHEMA',@level0name=N'dbo', @level1type=N'TABLE',@level1name=N'FIN_ITEM', @level2type=N'COLUMN',@level2name=N'RO_QTY1'
GO

EXEC sys.sp_addextendedproperty @name=N'MS_Description', @value=N'Promotion' , @level0type=N'SCHEMA',@level0name=N'dbo', @level1type=N'TABLE',@level1name=N'FIN_ITEM', @level2type=N'COLUMN',@level2name=N'CRITICAL_LEVEL1'
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__ITEM___6576FE24]  DEFAULT ((0)) FOR [ITEM_ID]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__ITEM___666B225D]  DEFAULT ('Nil') FOR [ITEM_TITLE]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__ITEM___675F4696]  DEFAULT ('Nil') FOR [ITEM_SHORT]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__AC_LE__68536ACF]  DEFAULT ((4)) FOR [AC_LEVEL]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__ED_ST__69478F08]  DEFAULT ((0)) FOR [ED_STATUS]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__ITEM___6A3BB341]  DEFAULT ((0)) FOR [ITEM_OEM]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__manua__6B2FD77A]  DEFAULT ((0)) FOR [manualid]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__barco__6C23FBB3]  DEFAULT ((0)) FOR [barcodeid]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__UOM_I__6D181FEC]  DEFAULT ((1)) FOR [UOM_ID]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__COUNT__6E0C4425]  DEFAULT ((1)) FOR [COUNTRY_ID]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemBK__TNOT__6F00685E]  DEFAULT ((0)) FOR [TNOT]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemBK__OQTY__6FF48C97]  DEFAULT ((0)) FOR [OQTY]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemBK__OAMT__70E8B0D0]  DEFAULT ((0)) FOR [OAMT]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemBK__CQTY__71DCD509]  DEFAULT ((0)) FOR [CQTY]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemBK__CAMT__72D0F942]  DEFAULT ((0)) FOR [CAMT]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__avg_c__73C51D7B]  DEFAULT ((0)) FOR [avg_cost]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__Mr_Co__74B941B4]  DEFAULT ((0)) FOR [Mr_Cost]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__ITEM___75AD65ED]  DEFAULT ((0)) FOR [ITEM_NATURE]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__MIN_L__76A18A26]  DEFAULT ((0)) FOR [MIN_LEVEL]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__MAX_L__7795AE5F]  DEFAULT ((0)) FOR [MAX_LEVEL]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__RO_QT__7889D298]  DEFAULT ((0)) FOR [RO_QTY]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__CRITI__797DF6D1]  DEFAULT ((0)) FOR [CRITICAL_LEVEL]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__VISAC__7A721B0A]  DEFAULT ((0)) FOR [VISACARD_RATE]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__SALES__7B663F43]  DEFAULT ((0)) FOR [SALES_RATE]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__COST___7C5A637C]  DEFAULT ((0)) FOR [COST_RATE]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__DISC___7D4E87B5]  DEFAULT ((0)) FOR [DISC_P1]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__DISC___7E42ABEE]  DEFAULT ((0)) FOR [DISC_P2]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__DISC___7F36D027]  DEFAULT ((0)) FOR [DISC_P3]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__DISC___002AF460]  DEFAULT ((0)) FOR [DISC_P4]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__GL_SA__011F1899]  DEFAULT ((0)) FOR [GL_SALES_ID]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__GL_PU__02133CD2]  DEFAULT ((0)) FOR [GL_PUR_ID]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__GL_CO__0307610B]  DEFAULT ((0)) FOR [GL_CONS_ID]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__GL_DI__03FB8544]  DEFAULT ((0)) FOR [GL_DISC_ID]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__GL_ST__04EFA97D]  DEFAULT ((0)) FOR [GL_STAX_ID]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__STAX___05E3CDB6]  DEFAULT ((0)) FOR [STAX_REG]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__STAX___06D7F1EF]  DEFAULT ((0)) FOR [STAX_UNREG]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__cproc__07CC1628]  DEFAULT ((0)) FOR [cprocess_id]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__qtycd__08C03A61]  DEFAULT ((0)) FOR [qtycdebit]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__qtycc__09B45E9A]  DEFAULT ((0)) FOR [qtyccredit]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__amtcd__0AA882D3]  DEFAULT ((0)) FOR [amtcdebit]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__amtcc__0B9CA70C]  DEFAULT ((0)) FOR [amtccredit]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__QTYTC__0C90CB45]  DEFAULT ((0)) FOR [QTYTCBAL]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__amttc__0D84EF7E]  DEFAULT ((0)) FOR [amttcbal]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__qtyne__0E7913B7]  DEFAULT ((0)) FOR [qtynetbal]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__amtne__0F6D37F0]  DEFAULT ((0)) FOR [amtnetbal]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__qtyne__10615C29]  DEFAULT ((0)) FOR [qtynetclosing]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__amtne__11558062]  DEFAULT ((0)) FOR [amtnetclosing]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__co_id__1249A49B]  DEFAULT ((0)) FOR [co_id]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__OQTY1__133DC8D4]  DEFAULT ((0)) FOR [OQTY1]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__OAMT1__1431ED0D]  DEFAULT ((0)) FOR [OAMT1]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__CQTY1__15261146]  DEFAULT ((0)) FOR [CQTY1]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__CAMT1__161A357F]  DEFAULT ((0)) FOR [CAMT1]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__TNOT1__170E59B8]  DEFAULT ((0)) FOR [TNOT1]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__MIN_L__18027DF1]  DEFAULT ((0)) FOR [MIN_LEVEL1]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__MAX_L__18F6A22A]  DEFAULT ((0)) FOR [MAX_LEVEL1]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__RO_QT__19EAC663]  DEFAULT ((0)) FOR [RO_QTY1]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__CRITI__1ADEEA9C]  DEFAULT ((0)) FOR [CRITICAL_LEVEL1]
GO

ALTER TABLE [dbo].[FIN_ITEM] ADD  CONSTRAINT [DF__fin_itemB__BARCO__1BD30ED5]  DEFAULT ((0)) FOR [BARCODEID_WS]
GO


