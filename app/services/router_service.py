"""
Task Routing Engine.
Classifies MAP categories to organizational departments and assigns managers.

Architecture: Rule-based routing with keyword fuzzy matching for unknown categories,
plus a pluggable interface so an ML-based router can later replace this.

Routing strategy (in order):
  1. Exact match on category → department lookup table
  2. Keyword scan — if category contains a known keyword, route to that department
  3. Fallback — route to Compliance Team (catch-all for truly unknown categories)
"""

import logging
from dataclasses import dataclass
from typing import Optional, Protocol

from app.config.org_hierarchy import CATEGORY_ROUTING, ORG_HIERARCHY, PRIORITY_SEVERITY

logger = logging.getLogger("org_orchestrator.router")


# ── Routing result ──────────────────────────────────────────────────────────

@dataclass(frozen=True)
class RoutingDecision:
    """Immutable result of a routing decision."""

    department: str
    manager: str
    manager_email: str
    division: str
    severity: int
    escalation_manager: str
    escalation_email: str
    routing_method: str  # "exact" | "keyword" | "fallback"


# ── Router protocol (interface for future ML replacement) ───────────────────

class TaskRouter(Protocol):
    """Protocol defining the routing interface."""

    def route(self, category: str, priority: str) -> RoutingDecision: ...


# ── Keyword → department mapping for fuzzy matching ─────────────────────────

KEYWORD_DEPARTMENT_MAP: dict[str, str] = {
    # IT Security keywords
    "cyber": "IT Security",
    "security": "IT Security",
    "infosec": "IT Security",
    "hack": "IT Security",
    "malware": "IT Security",
    "phishing": "IT Security",
    "firewall": "IT Security",
    "vulnerability": "IT Security",
    "penetration": "IT Security",
    "encryption": "IT Security",
    "mfa": "IT Security",
    "authentication": "IT Security",
    "access": "IT Security",
    "password": "IT Security",
    "patch": "IT Security",
    "endpoint": "IT Security",
    "siem": "IT Security",
    "soc": "IT Security",
    "disaster": "IT Security",
    "recovery": "IT Security",
    "backup": "IT Security",
    "api": "IT Security",
    "cloud": "IT Security",
    "network": "IT Security",
    "physical_security": "IT Security",
    # Data Governance keywords
    "data": "Data Governance",
    "privacy": "Data Governance",
    "gdpr": "Data Governance",
    "dpdp": "Data Governance",
    "consent": "Data Governance",
    "retention": "Data Governance",
    "pii": "Data Governance",
    "breach": "Data Governance",
    "dlp": "Data Governance",
    # Compliance keywords
    "kyc": "Compliance Team",
    "aml": "Compliance Team",
    "compliance": "Compliance Team",
    "regulatory": "Compliance Team",
    "sanction": "Compliance Team",
    "fatf": "Compliance Team",
    "rbi": "Compliance Team",
    "sebi": "Compliance Team",
    "reporting": "Compliance Team",
    "governance": "Compliance Team",
    "esg": "Compliance Team",
    "vendor": "Compliance Team",
    # Human Resources keywords
    "hr": "Human Resources",
    "employee": "Human Resources",
    "training": "Human Resources",
    "conduct": "Human Resources",
    "posh": "Human Resources",
    "leave": "Human Resources",
    "staff": "Human Resources",
    "workforce": "Human Resources",
    "hiring": "Human Resources",
    "onboarding": "Human Resources",
    "accessibility": "Human Resources",
    # Risk Operations keywords
    "fraud": "Risk Operations",
    "risk": "Risk Operations",
    "credit": "Risk Operations",
    "market": "Risk Operations",
    "stress": "Risk Operations",
    "var": "Risk Operations",
    "operational": "Risk Operations",
    "loss": "Risk Operations",
    "monitoring": "Risk Operations",
    # Finance keywords
    "finance": "Finance",
    "capital": "Finance",
    "liquidity": "Finance",
    "lcr": "Finance",
    "nsfr": "Finance",
    "crar": "Finance",
    "reconcil": "Finance",
    "nostro": "Finance",
    "accounting": "Finance",
    "settlement": "Finance",
    "treasury": "Finance",
    # Legal keywords
    "legal": "Legal",
    "litigation": "Legal",
    "contract": "Legal",
    "lawsuit": "Legal",
    "court": "Legal",
    "lei": "Legal",
    "arbitration": "Legal",
    # Operations keywords
    "operations": "Operations",
    "continuity": "Operations",
    "bcp": "Operations",
    "branch": "Operations",
    "atm": "Operations",
    "migration": "Operations",
    "process": "Operations",
}


# ── Rule-based implementation ───────────────────────────────────────────────

DEFAULT_DEPARTMENT = "Compliance Team"


class RuleBasedRouter:
    """
    Routes tasks using a three-tier strategy:
      1. Exact category → department lookup
      2. Keyword-based fuzzy matching against the category string
      3. Fallback to Compliance Team

    Accepts ANY category string — never rejects unknown categories.
    """

    def __init__(
        self,
        routing_map: Optional[dict[str, str]] = None,
        org_hierarchy: Optional[dict] = None,
        priority_severity: Optional[dict[str, int]] = None,
        keyword_map: Optional[dict[str, str]] = None,
    ) -> None:
        self._routing_map = routing_map or CATEGORY_ROUTING
        self._hierarchy = org_hierarchy or ORG_HIERARCHY
        self._priority_severity = priority_severity or PRIORITY_SEVERITY
        self._keyword_map = keyword_map or KEYWORD_DEPARTMENT_MAP

    def _keyword_match(self, category_key: str) -> Optional[str]:
        """Try to match category against keyword table. Returns department or None."""
        # Check if any keyword appears as a substring in the category
        for keyword, department in self._keyword_map.items():
            if keyword in category_key:
                return department
        return None

    def route(self, category: str, priority: str) -> RoutingDecision:
        """Determine department, manager, and severity for any category + priority."""
        # Normalize input
        category_key = category.strip().lower().replace(" ", "_").replace("-", "_")
        priority_key = priority.strip().lower()

        # Strategy 1: Exact match
        department_name = self._routing_map.get(category_key)
        routing_method = "exact"

        # Strategy 2: Keyword fuzzy match
        if department_name is None:
            department_name = self._keyword_match(category_key)
            routing_method = "keyword"

        # Strategy 3: Fallback
        if department_name is None:
            department_name = DEFAULT_DEPARTMENT
            routing_method = "fallback"
            logger.info(
                "Unknown category '%s' — routed to fallback department '%s'",
                category_key,
                DEFAULT_DEPARTMENT,
            )

        # Lookup department details from org hierarchy
        dept_info = self._hierarchy.get(department_name)
        if dept_info is None:
            department_name = DEFAULT_DEPARTMENT
            dept_info = self._hierarchy[department_name]
            routing_method = "fallback"

        # Calculate severity
        severity = self._priority_severity.get(priority_key, 3)

        logger.debug(
            "Routed '%s' [%s] → %s (method=%s, severity=%d)",
            category_key,
            priority_key,
            department_name,
            routing_method,
            severity,
        )

        return RoutingDecision(
            department=department_name,
            manager=dept_info["manager"],
            manager_email=dept_info["email"],
            division=dept_info["division"],
            severity=severity,
            escalation_manager=dept_info["escalation_manager"],
            escalation_email=dept_info["escalation_email"],
            routing_method=routing_method,
        )


# ── Singleton for dependency injection ──────────────────────────────────────

_router_instance: Optional[RuleBasedRouter] = None


def get_router() -> RuleBasedRouter:
    """Return (or create) the singleton router instance."""
    global _router_instance
    if _router_instance is None:
        _router_instance = RuleBasedRouter()
    return _router_instance
