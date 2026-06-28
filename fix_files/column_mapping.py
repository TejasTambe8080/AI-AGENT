"""
Column Mapping Configuration
Maps actual Excel column names to the expected names in the code
"""

COLUMN_MAPPING = {
    'sales': {
        # Actual column name -> Expected column name
        'Project: Project Name': 'Project',
        'Unit Number': 'Unit',
        'Primary Customer: Full Name': 'Customer Name',
        'Total Agreement Amount': 'Booking Value',
        'Total Payment Received': 'Payment Received',
        'Sales Stage': 'Status',
        'Sales Owner': 'Sales Owner',
        'Type': 'Product Type',
        'Booking Date': 'Booking Date',
        'SAP Customer Code': 'Customer Code'
    },
    'construction': {
        'Tower': 'Tower',
        'Activity': 'Milestone',
        'Actual Progress %': 'Actual Progress',
        'Delay Days': 'Delay Days',
        'Delay Reason': 'Delay Reason',
        'Planned Cost INR': 'Planned Cost',
        'Actual Cost INR': 'Actual Cost',
        'Additional Cost Expected INR': 'Cost Impact',
        'Responsible Owner': 'Responsible Owner',
        'Dependency Function': 'Dependency Function',
        'Linked Collection Milestone': 'Linked Collection Milestone',
        'Planned Start': 'Planned Date',
        'Planned Finish': 'Planned Finish Date'
    },
    'collections': {
        'Project Name': 'Project',
        'Unit Number': 'Unit',
        'SAP Customer Code': 'Customer Code',
        'Customer Name': 'Customer Name',
        'Agreement Value': 'Agreement Value',
        'Milestone Linked': 'Milestone',
        'Demand Raised Date': 'Demand Raised Date',
        'Demand Amount': 'Demand Raised',
        'Due Date': 'Due Date',
        'Amount Collected': 'Amount Collected',
        'Outstanding Amount': 'Outstanding',
        'Days Overdue': 'Overdue Days',
        'Collection Status': 'Collection Status',
        'Collections Owner': 'Collections Owner',
        'Customer Risk Flag': 'Customer Risk Flag',
        'Remarks': 'Remarks',
        'Sales Owner': 'Sales Owner'
    },
    'aop': {
        'Project Name': 'Project',
        'Month': 'Month',
        'Metric': 'Metric',
        'Target Value': 'Target Value'
    }
}

# For AOP - different sheets have different structures
AOP_SHEET_MAPPING = {
    'Summary Targets': {
        'Month': 'Month',
        'Booking Value Target': 'Target Value',
        'Collections Target': 'Target Value',
        'CoC Target': 'Target Value',
        'Other Cost Target': 'Target Value',
        'NCF Pre-BD Target': 'Target Value',
        'PAT Target': 'Target Value'
    },
    'Sales Targets': {
        'Project Name': 'Project',
        'Month': 'Month',
        '1BHK Units Target': '1BHK Target',
        '2BHK Units Target': '2BHK Target',
        '3BHK Units Target': '3BHK Target',
        'Total Units Target': 'Total Units Target',
        'Booking Value Target': 'Target Value',
        'Sales Head': 'Sales Head'
    },
    'Collections Targets': {
        'Project Name': 'Project',
        'Tower': 'Tower',
        'Construction Milestone': 'Milestone',
        'Milestone Target Date': 'Target Date',
        'Demand Trigger %': 'Demand Trigger',
        'Expected Demand Value': 'Target Value',
        'Expected Collection Deadline': 'Deadline',
        'Month': 'Month'
    },
    'Construction CoC Targets': {
        'Project Name': 'Project',
        'Tower': 'Tower',
        'Month': 'Month',
        'Activity / Milestone': 'Milestone',
        'Planned Progress %': 'Target Progress',
        'Planned CoC': 'Target Cost',
        'Planned Start Date': 'Start Date',
        'Planned Finish Date': 'Finish Date'
    }
}