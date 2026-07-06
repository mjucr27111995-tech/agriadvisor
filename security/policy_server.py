"""Policy server for validating tool calls and responses against declarative rules."""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any

import structlog
import yaml
from pydantic import BaseModel, Field

logger = structlog.get_logger(__name__)

POLICIES_PATH = Path(__file__).parent / "policies.yaml"

PEST_RELATED_TOOLS = frozenset({
    "get_pest_management",
    "recommend_pesticide",
    "pest_control",
    "crop_protection",
    "ipm_recommendation",
})


class PolicyAction(str, Enum):
    BLOCK = "BLOCK"
    WARN = "WARN"
    PASS = "PASS"
    ENFORCE = "ENFORCE"
    ANONYMIZE = "ANONYMIZE"


class PolicyResult(BaseModel):
    allowed: bool = True
    violations: list[str] = Field(default_factory=list)
    action: PolicyAction = PolicyAction.PASS


class PolicyServer:
    """Loads policies.yaml and validates tool calls and responses."""

    def __init__(self, policies_path: Path = POLICIES_PATH) -> None:
        self._policies = self._load_policies(policies_path)
        logger.info(
            "policy_server.initialized",
            policies_loaded=list(self._policies.keys()),
        )

    @staticmethod
    def _load_policies(path: Path) -> dict[str, Any]:
        try:
            with path.open("r", encoding="utf-8") as f:
                policies: dict[str, Any] = yaml.safe_load(f)
            return policies
        except FileNotFoundError:
            logger.error("policy_server.policies_not_found", path=str(path))
            raise
        except yaml.YAMLError as exc:
            logger.error("policy_server.invalid_yaml", error=str(exc))
            raise

    def validate_tool_call(
        self, tool_name: str, arguments: dict[str, Any]
    ) -> PolicyResult:
        """Validate a tool call against all applicable policies."""
        violations: list[str] = []
        action = PolicyAction.PASS

        self._check_banned_substances_in_tool(tool_name, arguments, violations)
        self._check_budget_limits(tool_name, arguments, violations)

        if violations:
            action = self._determine_action(violations)
            allowed = action != PolicyAction.BLOCK
            logger.warning(
                "policy_server.tool_call_violation",
                tool_name=tool_name,
                violations=violations,
                action=action.value,
            )
        else:
            allowed = True

        return PolicyResult(allowed=allowed, violations=violations, action=action)

    def validate_response(self, response_text: str) -> PolicyResult:
        """Validate response text against safety policies."""
        violations: list[str] = []
        action = PolicyAction.PASS

        self._check_banned_substances_in_text(response_text, violations)
        self._check_blocked_patterns(response_text, violations)

        if violations:
            action = self._determine_action(violations)
            allowed = action != PolicyAction.BLOCK
            logger.warning(
                "policy_server.response_violation",
                violations=violations,
                action=action.value,
            )
        else:
            allowed = True

        return PolicyResult(allowed=allowed, violations=violations, action=action)

    def _check_banned_substances_in_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        violations: list[str],
    ) -> None:
        policy = self._policies.get("banned_substances")
        if not policy:
            return

        if tool_name not in PEST_RELATED_TOOLS:
            return

        substances: list[str] = policy.get("substances", [])
        args_text = " ".join(str(v) for v in arguments.values()).lower()

        for substance in substances:
            if substance.replace("_", " ") in args_text or substance in args_text:
                violations.append(
                    f"Banned substance '{substance}' detected in tool call '{tool_name}'"
                )

    def _check_banned_substances_in_text(
        self, text: str, violations: list[str]
    ) -> None:
        policy = self._policies.get("banned_substances")
        if not policy:
            return

        substances: list[str] = policy.get("substances", [])
        text_lower = text.lower()

        for substance in substances:
            normalized = substance.replace("_", " ")
            if normalized in text_lower or substance in text_lower:
                violations.append(
                    f"Banned substance '{substance}' mentioned in response"
                )

    def _check_budget_limits(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        violations: list[str],
    ) -> None:
        policy = self._policies.get("budget_limits")
        if not policy:
            return

        if "purchase" not in tool_name and "order" not in tool_name:
            return

        amount = arguments.get("amount_inr") or arguments.get("total_inr")
        if amount is None:
            return

        try:
            amount_val = float(amount)
        except (TypeError, ValueError):
            violations.append(f"Invalid amount value: {amount}")
            return

        max_single: float = policy.get("max_single_order_inr", 50000)
        requires_approval: float = policy.get("requires_human_approval_above", 5000)

        if amount_val > max_single:
            violations.append(
                f"Order amount ₹{amount_val} exceeds maximum ₹{max_single}"
            )
        elif amount_val > requires_approval:
            violations.append(
                f"Order amount ₹{amount_val} requires human approval (threshold ₹{requires_approval})"
            )

    def _check_blocked_patterns(self, text: str, violations: list[str]) -> None:
        policy = self._policies.get("advice_safety")
        if not policy:
            return

        patterns: list[str] = policy.get("blocked_patterns", [])
        text_lower = text.lower()

        for pattern in patterns:
            if pattern.lower() in text_lower:
                violations.append(f"Blocked pattern detected: '{pattern}'")

    def _determine_action(self, violations: list[str]) -> PolicyAction:
        for v in violations:
            if "Banned substance" in v or "exceeds maximum" in v:
                return PolicyAction.BLOCK
        for v in violations:
            if "requires human approval" in v:
                return PolicyAction.ENFORCE
        return PolicyAction.WARN
