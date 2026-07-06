"""ADK-compatible guardrail hooks for tool calls and responses."""

from __future__ import annotations

from typing import Any

import structlog

from agriadvisor.security.policy_server import PolicyAction, PolicyResult, PolicyServer

logger = structlog.get_logger(__name__)

_policy_server: PolicyServer | None = None


def _get_policy_server() -> PolicyServer:
    global _policy_server
    if _policy_server is None:
        _policy_server = PolicyServer()
    return _policy_server


def before_tool_call(tool_name: str, arguments: dict[str, Any]) -> PolicyResult:
    """Validate tool call before execution. Blocks if policy violated."""
    server = _get_policy_server()
    result = server.validate_tool_call(tool_name, arguments)

    if not result.allowed:
        logger.error(
            "guardrail.tool_call_blocked",
            tool_name=tool_name,
            violations=result.violations,
            action=result.action.value,
        )
    elif result.violations:
        logger.warning(
            "guardrail.tool_call_warning",
            tool_name=tool_name,
            violations=result.violations,
            action=result.action.value,
        )

    return result


def after_tool_call(tool_name: str, result: Any) -> PolicyResult:
    """Scan tool call result for banned content."""
    server = _get_policy_server()

    result_text = str(result) if not isinstance(result, str) else result
    policy_result = server.validate_response(result_text)

    if not policy_result.allowed:
        logger.error(
            "guardrail.tool_result_blocked",
            tool_name=tool_name,
            violations=policy_result.violations,
            action=policy_result.action.value,
        )
    elif policy_result.violations:
        logger.warning(
            "guardrail.tool_result_warning",
            tool_name=tool_name,
            violations=policy_result.violations,
            action=policy_result.action.value,
        )

    return policy_result


def before_response(response_text: str) -> PolicyResult:
    """Final safety check before sending response to farmer."""
    server = _get_policy_server()
    policy_result = server.validate_response(response_text)

    if not policy_result.allowed:
        logger.error(
            "guardrail.response_blocked",
            violations=policy_result.violations,
            action=policy_result.action.value,
        )
    elif policy_result.action == PolicyAction.WARN:
        logger.warning(
            "guardrail.response_warning",
            violations=policy_result.violations,
        )

    return policy_result
