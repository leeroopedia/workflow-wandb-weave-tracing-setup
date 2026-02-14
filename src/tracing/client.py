"""Weave client initialization and session management.

Handles the lifecycle of a Weave tracing session: initialization,
authentication, and graceful shutdown with trace flushing.

References:
    - weave/trace/api.py (init, finish)
    - weave/trace/weave_init.py (init_weave)
"""

import logging
from typing import Any

import weave
from weave.trace.weave_client import WeaveClient

logger = logging.getLogger(__name__)


def initialize_weave(
    project_name: str,
    *,
    settings: dict[str, Any] | None = None,
    global_postprocess_inputs: Any | None = None,
    global_postprocess_output: Any | None = None,
    global_attributes: dict[str, Any] | None = None,
) -> WeaveClient:
    """Initialize a Weave tracing session.

    Authenticates with Weights & Biases, creates a global client context,
    and enables automatic integration patching for LLM providers.

    Args:
        project_name: W&B project name. Format "entity/project" or just "project".
            If only project name is given, uses your default W&B entity.
        settings: Optional client configuration dict.
        global_postprocess_inputs: Function applied to all op inputs after
            each op's own postprocessing.
        global_postprocess_output: Function applied to all op outputs after
            each op's own postprocessing.
        global_attributes: Dict of attributes applied to all traces.

    Returns:
        An initialized WeaveClient instance.

    Raises:
        ValueError: If project_name is empty.

    Example:
        >>> client = initialize_weave("my-team/my-project")
        >>> # All @weave.op decorated functions are now traced
    """
    if not project_name or not project_name.strip():
        raise ValueError("project_name must be a non-empty string")

    logger.info("Initializing Weave tracing for project: %s", project_name)

    client = weave.init(
        project_name,
        settings=settings,
        global_postprocess_inputs=global_postprocess_inputs,
        global_postprocess_output=global_postprocess_output,
        global_attributes=global_attributes,
    )

    logger.info("Weave client initialized successfully")
    return client


def finalize_session() -> None:
    """Finalize the Weave tracing session.

    Flushes all pending traces to the backend and tears down the global
    client context. Always call this at the end of your script to avoid
    data loss.

    Example:
        >>> initialize_weave("my-project")
        >>> # ... run traced functions ...
        >>> finalize_session()
    """
    logger.info("Finalizing Weave session — flushing pending traces...")
    weave.finish()
    logger.info("Weave session finalized")
