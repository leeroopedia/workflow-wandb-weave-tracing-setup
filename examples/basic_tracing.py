#!/usr/bin/env python3
"""Basic Weave tracing example.

A minimal, self-contained example demonstrating the core tracing workflow:
  1. Initialize Weave
  2. Decorate functions with @weave.op
  3. Call them to generate traces
  4. Finalize the session

Usage:
    python examples/basic_tracing.py
"""

import weave


# ── Step 1: Initialize ──
# Replace with your W&B entity/project
weave.init("weave-tracing-demo")


# ── Step 2: Decorate functions ──
@weave.op()
def greet(name: str) -> str:
    """Generate a greeting."""
    return f"Hello, {name}!"


@weave.op()
def process_names(names: list[str]) -> list[str]:
    """Process a list of names by greeting each one.

    This creates a parent call with child calls for each greet(),
    visible as a call tree in the Weave UI.
    """
    return [greet(name) for name in names]


# ── Step 3: Execute traced functions ──
result = process_names(["Alice", "Bob", "Charlie"])
print("Results:", result)

# ── Step 4: Finalize ──
weave.finish()
print("Done! Check your traces at https://wandb.ai")
