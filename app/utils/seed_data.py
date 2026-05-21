"""
Demo Seed Data Generator.
Produces 15 randomized sample MAPs on each execution from a pool of 40+ templates.
Each run shuffles the pool and picks 15, with randomized deadlines and priorities.
"""

import random
from typing import Any

# ── Pool of 40+ MAP templates spanning every department ─────────────────────

_MAP_TEMPLATES: list[dict[str, Any]] = [
    # ── IT Security / Cybersecurity ──────────────────────────────────────────
    {
        "title": "Enable MFA for all employees",
        "category": "cybersecurity",
        "source": "RBI Circular 2024/03",
        "description": "All employees must use multi-factor authentication for all internal banking systems and VPN access",
    },
    {
        "title": "Implement endpoint detection and response (EDR)",
        "category": "cybersecurity",
        "source": "CERT-In Advisory",
        "description": "Deploy EDR agents on all endpoints including branch terminals and ATM controllers",
    },
    {
        "title": "Conduct penetration testing on internet-facing systems",
        "category": "information_security",
        "source": "RBI IT Framework",
        "description": "Annual VAPT assessment must cover all internet-facing applications, APIs, and network perimeter",
    },
    {
        "title": "Rotate all privileged account credentials",
        "category": "access_control",
        "source": "ISO 27001 Audit Finding",
        "description": "All admin, root, and service account passwords must be rotated within 90-day cycles",
    },
    {
        "title": "Patch critical vulnerabilities within SLA",
        "category": "cybersecurity",
        "source": "CERT-In Directive 2024",
        "description": "Critical CVEs rated 9.0+ must be patched within 72 hours of disclosure across all production systems",
    },
    {
        "title": "Implement network segmentation for SWIFT infrastructure",
        "category": "information_security",
        "source": "SWIFT CSP v2024",
        "description": "Isolate SWIFT messaging infrastructure in a dedicated secure zone with strict firewall rules",
    },
    {
        "title": "Deploy DLP solution for email and cloud storage",
        "category": "data_protection",
        "source": "Data Privacy Board Order",
        "description": "Implement data loss prevention controls to detect and block sensitive data exfiltration via email and cloud uploads",
    },
    # ── KYC / AML / Compliance ──────────────────────────────────────────────
    {
        "title": "Update KYC for all high-risk clients",
        "category": "kyc",
        "source": "SEBI Circular SEBI/HO/2024",
        "description": "Re-verify identity documents and beneficial ownership for all clients classified as high-risk within 60 days",
    },
    {
        "title": "Implement enhanced transaction monitoring for AML",
        "category": "aml",
        "source": "FATF Mutual Evaluation",
        "description": "Upgrade AML transaction monitoring rules to detect layering, structuring, and cross-border suspicious patterns",
    },
    {
        "title": "File suspicious transaction reports (STRs) backlog",
        "category": "aml",
        "source": "FIU-IND Directive",
        "description": "Clear all pending STR filings from the last quarter and establish automated filing pipeline",
    },
    {
        "title": "Screen all customers against updated sanctions list",
        "category": "sanctions",
        "source": "OFAC/UN Sanctions Update",
        "description": "Re-screen entire customer base against the latest consolidated sanctions list including OFAC, UN, and EU lists",
    },
    {
        "title": "Submit quarterly regulatory compliance report",
        "category": "regulatory_reporting",
        "source": "RBI Master Direction",
        "description": "Compile and submit the quarterly report on compliance with all applicable RBI circulars and directions",
    },
    # ── HR / People ─────────────────────────────────────────────────────────
    {
        "title": "Conduct mandatory anti-money laundering training",
        "category": "employee_training",
        "source": "PMLA Act Requirement",
        "description": "All front-office and relationship management staff must complete AML/CFT training with assessment",
    },
    {
        "title": "Update employee code of conduct policy",
        "category": "code_of_conduct",
        "source": "Board Resolution 2024/Q2",
        "description": "Revise code of conduct to include social media policy, insider trading provisions, and whistleblower protections",
    },
    {
        "title": "Implement mandatory leave policy for sensitive positions",
        "category": "hr_policy",
        "source": "RBI Circular on Internal Controls",
        "description": "All employees in treasury, trade finance, and fund management must take minimum 10 consecutive days leave annually",
    },
    {
        "title": "Complete annual sexual harassment prevention training",
        "category": "employee_training",
        "source": "POSH Act Compliance",
        "description": "All employees including contractual staff must complete POSH awareness training with signed acknowledgment",
    },
    # ── Risk / Fraud ────────────────────────────────────────────────────────
    {
        "title": "Implement real-time fraud detection for UPI transactions",
        "category": "fraud_monitoring",
        "source": "NPCI Circular",
        "description": "Deploy ML-based real-time fraud scoring for all UPI transactions exceeding Rs 10,000",
    },
    {
        "title": "Update operational risk event database",
        "category": "operational_risk",
        "source": "Basel III Framework",
        "description": "Catalog all operational risk events from last quarter including near-misses with root cause analysis",
    },
    {
        "title": "Conduct credit risk stress testing",
        "category": "credit_risk",
        "source": "RBI Stress Testing Guidelines",
        "description": "Run multi-scenario stress tests on the loan portfolio covering recession, rate hike, and sector-specific shocks",
    },
    {
        "title": "Review and update market risk limits",
        "category": "market_risk",
        "source": "ALCO Directive",
        "description": "Recalibrate VaR limits, stop-loss triggers, and position limits for all trading desks based on current market volatility",
    },
    # ── Finance ─────────────────────────────────────────────────────────────
    {
        "title": "Ensure capital adequacy ratio compliance",
        "category": "capital_adequacy",
        "source": "RBI Basel III Norms",
        "description": "Verify CRAR is above minimum threshold of 11.5% including capital conservation buffer and submit CRAR return",
    },
    {
        "title": "Submit liquidity coverage ratio (LCR) report",
        "category": "liquidity",
        "source": "RBI LCR Framework",
        "description": "Calculate and submit monthly LCR report ensuring the ratio exceeds the mandated 100% minimum",
    },
    {
        "title": "Reconcile nostro account balances",
        "category": "financial_reporting",
        "source": "Internal Audit Finding",
        "description": "Clear all unreconciled entries in nostro accounts older than 30 days and implement automated daily reconciliation",
    },
    # ── Data Governance ─────────────────────────────────────────────────────
    {
        "title": "Implement data retention and purging policy",
        "category": "data_privacy",
        "source": "DPDP Act 2023",
        "description": "Define retention periods for all PII data categories and implement automated purging for expired records",
    },
    {
        "title": "Conduct data protection impact assessment",
        "category": "gdpr",
        "source": "DPDP Act 2023",
        "description": "Complete DPIA for all new digital lending products collecting biometric and financial data",
    },
    {
        "title": "Establish data breach notification process",
        "category": "data_protection",
        "source": "CERT-In 6-Hour Rule",
        "description": "Document and test incident response process to notify CERT-In within 6 hours and affected customers within 72 hours",
    },
    # ── Legal ───────────────────────────────────────────────────────────────
    {
        "title": "Review all third-party vendor contracts for compliance clauses",
        "category": "contract",
        "source": "RBI Outsourcing Guidelines",
        "description": "Audit all active vendor agreements for mandatory compliance, audit rights, data protection, and exit clauses",
    },
    {
        "title": "Respond to regulatory show-cause notice",
        "category": "litigation",
        "source": "SEBI Show Cause Notice",
        "description": "Prepare and file detailed response to SEBI notice regarding alleged delays in disclosure obligations",
    },
    {
        "title": "Update legal entity identifier (LEI) registrations",
        "category": "legal",
        "source": "RBI LEI Mandate",
        "description": "Renew LEI codes for all group entities and ensure all large corporate borrowers have valid LEIs",
    },
    # ── Operations ──────────────────────────────────────────────────────────
    {
        "title": "Test business continuity plan (BCP)",
        "category": "business_continuity",
        "source": "RBI BCP Guidelines",
        "description": "Conduct full-scale BCP drill including DR site failover, communication tree activation, and recovery validation",
    },
    {
        "title": "Upgrade disaster recovery site infrastructure",
        "category": "disaster_recovery",
        "source": "RBI IT Framework",
        "description": "Ensure DR site has zero RPO for critical systems and RTO under 4 hours for all Tier-1 applications",
    },
    # ── Exotic / unusual categories (to test any-category handling) ─────────
    {
        "title": "Implement green finance ESG reporting framework",
        "category": "esg_reporting",
        "source": "BRSR Framework / SEBI",
        "description": "Develop ESG metrics dashboard and submit Business Responsibility and Sustainability Report for FY2024",
    },
    {
        "title": "Ensure ATM cash recycler compliance with new denomination rules",
        "category": "atm_operations",
        "source": "RBI Currency Management",
        "description": "Reconfigure all cash recyclers to handle updated denomination mix and counterfeit detection standards",
    },
    {
        "title": "Migrate legacy core banking module to cloud",
        "category": "cloud_migration",
        "source": "Digital Transformation Roadmap",
        "description": "Complete Phase 2 migration of loan origination and account opening modules to approved cloud infrastructure",
    },
    {
        "title": "Audit API gateway rate limiting and throttling",
        "category": "api_security",
        "source": "Open Banking Standards",
        "description": "Verify all public and partner APIs enforce rate limiting, OAuth2 authentication, and request payload validation",
    },
    {
        "title": "Implement customer consent management platform",
        "category": "consent_management",
        "source": "Account Aggregator Framework",
        "description": "Deploy consent artifact management system compliant with AA framework for all data-sharing use cases",
    },
    {
        "title": "Review outsourced call center compliance",
        "category": "vendor_compliance",
        "source": "RBI Outsourcing Guidelines",
        "description": "Conduct on-site audit of outsourced call center operations for data handling, call recording, and agent verification",
    },
    {
        "title": "Update treasury system for T+1 settlement cycle",
        "category": "settlement_systems",
        "source": "SEBI T+1 Settlement",
        "description": "Modify all trade processing and settlement workflows to comply with T+1 settlement mandate for equity trades",
    },
    {
        "title": "Implement AI model governance framework",
        "category": "ai_governance",
        "source": "RBI Discussion Paper on AI",
        "description": "Establish model risk management policy covering validation, bias testing, explainability, and ongoing monitoring for all ML models",
    },
    {
        "title": "Conduct physical security audit of data centers",
        "category": "physical_security",
        "source": "ISO 27001 Requirement",
        "description": "Audit biometric access controls, CCTV coverage, fire suppression systems, and visitor management at all DC locations",
    },
    {
        "title": "Review mobile banking app accessibility compliance",
        "category": "digital_accessibility",
        "source": "RPwD Act / WCAG 2.1",
        "description": "Ensure mobile banking app meets WCAG 2.1 AA standards for visually impaired and motor-disabled users",
    },
]

# ── Randomization helpers ───────────────────────────────────────────────────

_PRIORITIES = ["low", "medium", "high", "critical"]
_PRIORITY_WEIGHTS = [0.15, 0.35, 0.35, 0.15]  # realistic distribution


def _random_priority() -> str:
    """Pick a weighted random priority."""
    return random.choices(_PRIORITIES, weights=_PRIORITY_WEIGHTS, k=1)[0]


def _random_deadline() -> int:
    """Pick a realistic random deadline between 3 and 120 days."""
    return random.choice([3, 7, 14, 21, 30, 45, 60, 90, 120])


def generate_sample_maps(count: int = 15) -> list[dict[str, Any]]:
    """
    Generate `count` randomized sample MAPs from the template pool.
    Each call shuffles the pool and picks fresh random priorities/deadlines.
    """
    pool = _MAP_TEMPLATES.copy()
    random.shuffle(pool)
    selected = pool[:count]

    maps = []
    for template in selected:
        maps.append({
            "title": template["title"],
            "category": template["category"],
            "priority": _random_priority(),
            "deadline_days": _random_deadline(),
            "source": template["source"],
            "description": template["description"],
        })

    return maps
