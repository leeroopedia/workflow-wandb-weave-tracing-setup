#!/usr/bin/env python3
"""Object publishing and retrieval example.

Demonstrates how to publish Python objects to the Weave backend
for versioning, and retrieve them by reference.

Usage:
    python examples/publish_and_retrieve.py
"""

import weave

weave.init("weave-publish-demo")


# ── Publish an object ──
config = {
    "model_name": "gpt-4",
    "temperature": 0.7,
    "max_tokens": 1024,
}

ref = weave.publish(config, name="inference-config")
print(f"Published config at: {ref}")

# ── Retrieve the object ──
retrieved_ref = weave.ref("inference-config")
retrieved_config = retrieved_ref.get()
print(f"Retrieved config: {retrieved_config}")

# ── Publish an updated version ──
config["temperature"] = 0.3
config["max_tokens"] = 2048

ref_v2 = weave.publish(config, name="inference-config")
print(f"Published updated config at: {ref_v2}")

# ── Retrieve latest (automatically gets newest version) ──
latest = weave.ref("inference-config").get()
print(f"Latest config: {latest}")

weave.finish()
print("Done! Check your published objects at https://wandb.ai")
