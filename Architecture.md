# Godrej Properties - AI Agent Architecture

## 1. System Overview
┌─────────────────────────────────────────────────────────────────────┐
│ INPUT FILES (4 Excel Files) │
├─────────────────────────────────────────────────────────────────────┤
│ Sales Data │ Construction │ Collections │ AOP Targets │
│ (80 rows) │ (74 rows) │ (105 rows) │ (7 sheets) │
└─────────────────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────────┐
│ DATA INGESTION LAYER │
├─────────────────────────────────────────────────────────────────────┤
│ • Auto-detects header rows (Sales: row 0, Collections: row 3, │
│ Construction: row 2, AOP: sheet-specific) │
│ • Maps columns to standard names (Project, Unit, Milestone, etc.) │
│ • Handles multi-sheet AOP file │
└─────────────────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────────┐
│ DATA PROCESSING LAYER │
├─────────────────────────────────────────────────────────────────────┤
│ • Data Cleaning: Remove duplicates, handle missing values │
│ • Data Validation: Check required fields, data types │
│ • Data Linking: Join across files using Project, Unit, Customer │
│ • AOP Target Extraction: Dynamic target values from AOP sheets │
└─────────────────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────────┐
│ BUSINESS RULES ENGINE │
├─────────────────────────────────────────────────────────────────────┤
│ ┌──────────────────────────────────────────────────────────┐ │
│ │ Rule 1: Sales < 80% of AOP Target → Flag Sales Risk │ │
│ │ Rule 2: Product Mix Shortfall → Flag Material Shortfall │ │
│ │ Rule 3: Collections < 85% Target → Flag Collections Risk│ │
│ │ Rule 4: Customer Overdue > 30 Days → Collection Priority│ │
│ │ Rule 5: Milestone Done + No Collection → Cash Leakage │ │
│ │ Rule 6: Delay > 15 Days → Flag Construction Risk │ │
│ │ Rule 7: Delay + No Reason → Clarification Required │ │
│ │ Rule 8: Cost Overrun > 10% → Flag Cost Overrun │ │
│ │ Rule 9: Sales + Collections Risk → Cross-Functional │ │
│ │ Rule 10: Sales + Construction Risk → Cross-Functional │ │
│ │ Rule 11: Data Mismatches → Data Quality Report │ │
│ └──────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────────┐
│ OUTPUT GENERATION │
├─────────────────────────────────────────────────────────────────────┤
│ ┌────────────────────┐ ┌────────────────────┐ │
│ │ Final Report │ │ Cash Flow Report │ │
│ │ (Excel) │ │ (Excel) │ │
│ └────────────────────┘ └────────────────────┘ │
│ ┌────────────────────┐ ┌────────────────────┐ │
│ │ Progress Update │ │ Escalation Summary│ │
│ │ (Excel) │ │ (Excel) │ │
│ └────────────────────┘ └────────────────────┘ │
│ ┌────────────────────┐ ┌────────────────────┐ │
│ │ Action Plan │ │ Draft Emails │ │
│ │ (Excel) │ │ (Text files) │ │
│ └────────────────────┘ └────────────────────┘ │
│ ┌────────────────────┐ ┌────────────────────┐ │
│ │ Data Quality │ │ Clarification │ │
│ │ (Excel) │ │ Required (Excel) │ │
│ └────────────────────┘ └────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘

text

## 2. Data Flow Diagram
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ Sales Data │────▶│ │ │ │
└──────────────┘ │ │ │ │
│ Data Linker │────▶│ Rule Engine │
┌──────────────┐ │ │ │ │
│ Collections │────▶│ │ │ │
└──────────────┘ └──────────────┘ └──────────────┘
┌──────────────┐ │
│ Construction │────────────────────────────────────▶│
└──────────────┘ │
┌──────────────┐ │
│ AOP Targets │────────────────────────────────────▶│
└──────────────┘ │
▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ Final Report │◀────│ Output │◀────│ Violations │
└──────────────┘ │ Generator │ └──────────────┘
┌──────────────┐ │ │ ┌──────────────┐
│ Draft Emails │◀────│ │◀────│ Action Items │
└──────────────┘ └──────────────┘ └──────────────┘