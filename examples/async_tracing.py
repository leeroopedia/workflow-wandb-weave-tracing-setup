#!/usr/bin/env python3
"""Async function tracing example.

Demonstrates tracing async functions with @weave.op, including
concurrent execution and nested async call trees.

Usage:
    python examples/async_tracing.py
"""

import asyncio

import weave

weave.init("weave-async-demo")


@weave.op()
async def fetch_data(source: str) -> dict:
    """Simulate fetching data from a source."""
    # Simulate I/O delay
    await asyncio.sleep(0.1)
    return {"source": source, "records": 42}


@weave.op()
async def transform_data(data: dict) -> dict:
    """Transform fetched data."""
    return {
        "source": data["source"],
        "records": data["records"],
        "transformed": True,
    }


@weave.op()
async def run_pipeline(sources: list[str]) -> list[dict]:
    """Run a data pipeline across multiple sources concurrently.

    Each fetch_data and transform_data call is traced as a child
    of this pipeline call.
    """
    results = []
    for source in sources:
        raw = await fetch_data(source)
        transformed = await transform_data(raw)
        results.append(transformed)
    return results


async def main() -> None:
    results = await run_pipeline(["api-v1", "api-v2", "database"])
    for r in results:
        print(f"  {r['source']}: {r['records']} records (transformed={r['transformed']})")

    weave.finish()
    print("Done! Check your async traces at https://wandb.ai")


if __name__ == "__main__":
    asyncio.run(main())
