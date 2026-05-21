"""
Mock organizational hierarchy data.
Defines departments, managers, and escalation chains.
This can later be moved to a database-seeded table.
"""

ORG_HIERARCHY: dict = {
    "IT Security": {
        "manager": "Arjun Mehta",
        "email": "arjun.mehta@bank.ai",
        "phone": "+91-9001234567",
        "escalation_manager": "Priya Sharma",
        "escalation_email": "priya.sharma@bank.ai",
        "division": "Technology",
    },
    "Compliance Team": {
        "manager": "Neha Verma",
        "email": "neha.verma@bank.ai",
        "phone": "+91-9001234568",
        "escalation_manager": "Rajesh Iyer",
        "escalation_email": "rajesh.iyer@bank.ai",
        "division": "Legal & Compliance",
    },
    "Human Resources": {
        "manager": "Sunita Rao",
        "email": "sunita.rao@bank.ai",
        "phone": "+91-9001234569",
        "escalation_manager": "Vikram Singh",
        "escalation_email": "vikram.singh@bank.ai",
        "division": "People Operations",
    },
    "Risk Operations": {
        "manager": "Karan Gupta",
        "email": "karan.gupta@bank.ai",
        "phone": "+91-9001234570",
        "escalation_manager": "Meena Pillai",
        "escalation_email": "meena.pillai@bank.ai",
        "division": "Risk Management",
    },
    "Finance": {
        "manager": "Anand Bose",
        "email": "anand.bose@bank.ai",
        "phone": "+91-9001234571",
        "escalation_manager": "Deepa Nair",
        "escalation_email": "deepa.nair@bank.ai",
        "division": "Finance & Accounts",
    },
    "Data Governance": {
        "manager": "Lakshmi Krishnan",
        "email": "lakshmi.k@bank.ai",
        "phone": "+91-9001234572",
        "escalation_manager": "Rahul Joshi",
        "escalation_email": "rahul.joshi@bank.ai",
        "division": "Technology",
    },
    "Legal": {
        "manager": "Amit Deshpande",
        "email": "amit.d@bank.ai",
        "phone": "+91-9001234573",
        "escalation_manager": "Rajesh Iyer",
        "escalation_email": "rajesh.iyer@bank.ai",
        "division": "Legal & Compliance",
    },
    "Operations": {
        "manager": "Sneha Patil",
        "email": "sneha.patil@bank.ai",
        "phone": "+91-9001234574",
        "escalation_manager": "Vikram Singh",
        "escalation_email": "vikram.singh@bank.ai",
        "division": "Operations",
    },
}

# Category → Department routing table
CATEGORY_ROUTING: dict[str, str] = {
    "cybersecurity": "IT Security",
    "information_security": "IT Security",
    "access_control": "IT Security",
    "data_protection": "Data Governance",
    "data_privacy": "Data Governance",
    "gdpr": "Data Governance",
    "kyc": "Compliance Team",
    "aml": "Compliance Team",
    "regulatory_reporting": "Compliance Team",
    "sanctions": "Compliance Team",
    "hr_policy": "Human Resources",
    "employee_training": "Human Resources",
    "code_of_conduct": "Human Resources",
    "fraud_monitoring": "Risk Operations",
    "operational_risk": "Risk Operations",
    "credit_risk": "Risk Operations",
    "market_risk": "Risk Operations",
    "financial_reporting": "Finance",
    "capital_adequacy": "Finance",
    "liquidity": "Finance",
    "legal": "Legal",
    "litigation": "Legal",
    "contract": "Legal",
    "operations": "Operations",
    "business_continuity": "Operations",
    "disaster_recovery": "IT Security",
}

# Priority → severity score mapping
PRIORITY_SEVERITY: dict[str, int] = {
    "low": 1,
    "medium": 3,
    "high": 7,
    "critical": 10,
}
