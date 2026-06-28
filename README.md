# Godrej Properties - AI Site Performance & Cash Flow Agent

## Overview
An enterprise-grade AI-powered automation solution for analyzing site performance and cash flow for Godrej Properties. This system automates the monthly performance review process by ingesting data from multiple sources, applying business rules, and generating comprehensive reports with actionable insights.

## Features

### Core Capabilities
- **Automated Data Ingestion**: Reads and processes four Excel files automatically
- **Intelligent Data Linking**: Links data across sales, construction, collections, and AOP datasets
- **Business Rule Engine**: Applies configurable business rules with escalation logic
- **Comprehensive Analysis**: Analyzes sales, collections, construction, and cash flow performance
- **AI-Powered Summaries**: Generates executive summaries and recommendations using AI
- **Automated Reporting**: Creates Excel, HTML, JSON, and Markdown reports
- **Stakeholder Communications**: Generates draft emails for all stakeholders
- **Data Quality Monitoring**: Identifies data gaps and quality issues

### Business Rules Implemented
1. **Sales Rules**
   - Monthly booking value < 80% of AOP → Flag Sales Risk
   - Product mix shortfall identification

2. **Collections Rules**
   - Monthly collections < 85% of target → Flag Collections Risk
   - Customer overdue > 30 days → Mark Collection Priority
   - Milestone achieved but collection pending → Flag Cash Flow Leakage

3. **Construction Rules**
   - Milestone delayed > 15 days → Flag Construction Risk
   - Missing delay reason → Add to Clarification Required

4. **Cost Rules**
   - Actual cost exceeds target by > 10% → Flag Cost Overrun

5. **Cash Flow Rules**
   - Net cash flow calculation and variance analysis

6. **Escalation Rules**
   - Sales risk + Collections risk → Cross-functional escalation
   - Sales risk + Construction risk → Cross-functional escalation

7. **Data Quality Rules**
   - Mismatch detection across datasets
   - Missing required fields identification

## Project Structure
