# Weave Tracing Setup

> Instrument Python functions with W&B Weave to automatically capture inputs, outputs, and execution metadata for LLM application debugging and monitoring.

## Overview

### What is this?

This repository provides a structured, runnable workflow for setting up **function-level tracing** with [Weights & Biases Weave](https://wandb.me/weave). It walks through the complete process: installing the SDK, initializing a tracing session, decorating functions so their calls are recorded, and publishing versioned objects to the Weave backend.

### Why use this?

Building LLM applications involves many interconnected function calls — prompt construction, API calls, post-processing, and more. Without tracing, debugging failures or understanding performance requires manually adding print statements or logging. Weave tracing gives you:

- **Automatic call trees** — see exactly which functions called which, with timing
- **Input/output capture** — every argument and return value is recorded
- **Exception tracking** — errors are logged with full context before re-raising
- **Zero code changes** to calling code — just add decorators and initialize

### When to use this?

Use this workflow when you are:

- Starting a new Generative AI project and want observability from day one
- Debugging a multi-step LLM pipeline (prompt → model → post-processing)
- Adding tracing to an existing Python application with minimal code changes
- Setting up a team-shared trace store before building evaluations or monitoring

**Example use cases:**

- Tracing a RAG pipeline to see retrieval results alongside LLM responses
- Capturing inputs/outputs of data transformation functions in an ML pipeline
- Monitoring async API call patterns in a production LLM service
- Versioning configuration objects used across experiments

---

## Quick Start

### Prerequisites

- Python 3.10+
- A [Weights & Biases](https://wandb.ai) account (free tier available)
- W&B CLI authenticated (`wandb login`)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-wandb-weave-tracing-setup.git
cd workflow-wandb-weave-tracing-setup
pip install -r requirements.txt
```

### Basic Usage

```bash
# Verify your setup
python scripts/verify_setup.py

# Run the full tracing workflow
python scripts/run_tracing.py --project my-team/my-project

# Run with object publishing enabled
python scripts/run_tracing.py --project my-team/my-project --publish
```

Or run a minimal standalone example:

```bash
python examples/basic_tracing.py
```

---

## Project Structure

```
workflow-wandb-weave-tracing-setup/
├── README.md
├── requirements.txt
├── config/
│   └── default.yaml              # Default tracing configuration
├── src/
│   ├── __init__.py
│   ├── tracing/
│   │   ├── __init__.py
│   │   ├── client.py             # Weave client init and session finalization
│   │   └── ops.py                # @weave.op decorated functions
│   ├── objects/
│   │   ├── __init__.py
│   │   └── publisher.py          # Object publishing and retrieval helpers
│   └── utils/
│       ├── __init__.py
│       ├── config.py             # YAML config loading
│       └── logging_setup.py      # Structured logging setup
├── scripts/
│   ├── run_tracing.py            # Main entry point — full workflow
│   └── verify_setup.py           # Verify SDK and auth are working
├── examples/
│   ├── basic_tracing.py          # Minimal sync tracing example
│   ├── async_tracing.py          # Async function tracing example
│   └── publish_and_retrieve.py   # Object versioning example
├── tests/
│   └── test_config.py            # Config loading tests
└── .gitignore
```

**Why this structure?**

This is an observability/instrumentation workflow, not a training or serving pipeline. The structure reflects that:

- **`src/tracing/`** — Core concern: client lifecycle and op decoration
- **`src/objects/`** — Secondary concern: versioned object management
- **`src/utils/`** — Cross-cutting: config and logging (shared by scripts and examples)
- **`scripts/`** — Entry points with CLI argument parsing
- **`examples/`** — Self-contained, copy-pasteable examples for quick adoption

---

## Configuration

All settings can be configured via `config/default.yaml` or overridden with CLI flags.

### Key Parameters

| Parameter | Description | Default | CLI Flag |
|-----------|-------------|---------|----------|
| `project.name` | W&B project name (`entity/project` or `project`) | `weave-tracing-demo` | `--project` |
| `tracing.sample_rate` | Fraction of calls to trace (0.0–1.0) | `1.0` | `--sample-rate` |
| `tracing.enable_code_capture` | Capture source code for traced ops | `true` | — |
| `publishing.enabled` | Enable object publishing | `true` | `--publish` |
| `logging.level` | Log verbosity | `INFO` | `--log-level` |

### Environment Variables

| Variable | Description |
|----------|-------------|
| `WANDB_API_KEY` | W&B API key (alternative to `wandb login`) |
| `WANDB_ENTITY` | Default W&B entity/team |
| `WANDB_PROJECT` | Default W&B project |

---

## Detailed Usage

### Step-by-Step Guide

The workflow follows six steps, matching the Weave SDK's intended usage pattern:

#### Step 1: Install the SDK

```bash
pip install weave
# Or with optional integrations:
pip install "weave[openai,anthropic]"
```

#### Step 2: Initialize the Weave Client

```python
import weave

client = weave.init("my-team/my-project")
```

This authenticates with W&B, creates a global client, and auto-patches LLM provider libraries.

#### Step 3: Decorate Functions

```python
@weave.op()
def my_function(text: str) -> str:
    return text.upper()
```

The decorator supports sync, async, generator, and async generator functions. Nested calls automatically form parent-child relationships.

#### Step 4: Execute Traced Functions

```python
result = my_function("hello")  # Traced automatically
```

No changes to calling code required. The decorator intercepts the call and logs inputs, outputs, timing, and exceptions.

#### Step 5: Publish and Retrieve Objects

```python
ref = weave.publish({"accuracy": 0.95}, name="eval-results")
obj = weave.ref("eval-results").get()
```

Each publish with the same name creates a new version if the content hash differs.

#### Step 6: Finalize the Session

```python
weave.finish()
```

Flushes pending traces and closes the connection. Always call this at the end of scripts.

### Advanced Options

**Custom display names** for better readability in the UI:

```python
@weave.op(call_display_name="Summarize Document")
def summarize(doc: str) -> str:
    ...
```

**Sampling** for high-throughput scenarios:

```python
@weave.op(tracing_sample_rate=0.1)  # Trace 10% of calls
def high_volume_fn(x: int) -> int:
    ...
```

**Global input/output postprocessing** to redact sensitive data:

```python
def redact_pii(inputs: dict) -> dict:
    if "email" in inputs:
        inputs["email"] = "***"
    return inputs

weave.init("my-project", global_postprocess_inputs=redact_pii)
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/
```

### Code Style

This project follows standard Python conventions:

- Type hints on all function signatures
- Docstrings with Args/Returns sections
- `logging` module for output (not print statements in library code)

---

## References

- [Weave Documentation](https://wandb.me/weave) — Official Weave SDK docs
- [Weave GitHub Repository](https://github.com/wandb/weave) — Source code
- [W&B Quickstart](https://docs.wandb.ai/quickstart) — Getting started with Weights & Biases
- [`weave.op` API Reference](https://weave-docs.wandb.ai/reference/python-sdk/weave/trace/op) — Decorator parameters and behavior

---

## License

This project is provided under the [MIT License](https://opensource.org/licenses/MIT).
