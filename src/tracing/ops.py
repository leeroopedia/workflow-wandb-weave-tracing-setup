"""Traced operation definitions.

Demonstrates the @weave.op decorator for instrumenting functions.
The decorator captures inputs, outputs, timing, exceptions, and
parent-child call relationships automatically.

References:
    - weave/trace/op.py (op decorator)
    - weave/trace/op_protocol.py (Op protocol)
"""

import logging
from typing import Any

import weave

logger = logging.getLogger(__name__)


@weave.op()
def traced_function(text: str, multiplier: int = 2) -> dict[str, Any]:
    """A sample traced function that processes text.

    This function is decorated with @weave.op, so every call is
    automatically logged to the Weave backend with its inputs,
    output, and execution timing.

    Args:
        text: Input text to process.
        multiplier: Number of times to repeat the text.

    Returns:
        A dict containing the processed text and metadata.
    """
    result = text.strip() * multiplier
    return {
        "original": text,
        "processed": result,
        "length": len(result),
        "multiplier": multiplier,
    }


@weave.op()
async def traced_async_function(items: list[str]) -> dict[str, Any]:
    """A sample async traced function.

    Weave automatically detects async functions and wraps them
    appropriately. The tracing behavior is identical to sync functions.

    Args:
        items: List of strings to process.

    Returns:
        A dict with processed items and count.
    """
    processed = [item.upper() for item in items]
    return {
        "items": processed,
        "count": len(processed),
    }


@weave.op()
def traced_pipeline(text: str) -> dict[str, Any]:
    """A traced function that calls other traced functions.

    When traced functions call other traced functions, Weave
    automatically creates parent-child call relationships,
    forming a call tree visible in the UI.

    Args:
        text: Input text to feed through the pipeline.

    Returns:
        A dict with both stage results and the final output.
    """
    # Stage 1: initial processing — creates a child call
    stage1 = traced_function(text, multiplier=1)

    # Stage 2: further processing — creates another child call
    stage2 = traced_function(stage1["processed"], multiplier=3)

    return {
        "input": text,
        "stage1": stage1,
        "stage2": stage2,
        "final_output": stage2["processed"],
    }
