"""Object publishing and retrieval.

Provides helpers for saving versioned objects to the Weave backend
and retrieving them by reference URI.

References:
    - weave/trace/api.py (publish, ref)
"""

import logging
from typing import Any

import weave

logger = logging.getLogger(__name__)


def publish_object(obj: Any, name: str | None = None) -> Any:
    """Publish a Python object to the Weave backend.

    Creates a new version if the object's content hash differs from
    the latest version with the same name. Previous versions remain
    accessible by their specific digest.

    Args:
        obj: Any Python object (Op, Dataset, Model, dict, etc.).
        name: Name to publish under. Defaults to obj.name or class name.

    Returns:
        An ObjectRef pointing to the saved version.

    Example:
        >>> ref = publish_object({"accuracy": 0.95}, name="eval-results")
        >>> print(ref)  # weave:///entity/project/object/eval-results:abc123
    """
    logger.info("Publishing object: %s", name or type(obj).__name__)
    ref = weave.publish(obj, name=name)
    logger.info("Published successfully: %s", ref)
    return ref


def retrieve_object(location: str) -> Any:
    """Retrieve a previously published object from the Weave backend.

    Args:
        location: A Weave ref URI (full or short form).
            Full form: "weave:///entity/project/object/name:digest"
            Short form (requires weave.init): "name" or "name:version"

    Returns:
        The deserialized Python object.

    Example:
        >>> obj = retrieve_object("eval-results")
        >>> print(obj)  # {"accuracy": 0.95}
    """
    logger.info("Retrieving object: %s", location)
    ref = weave.ref(location)
    obj = ref.get()
    logger.info("Retrieved object of type: %s", type(obj).__name__)
    return obj
