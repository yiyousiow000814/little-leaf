"""Render offline delivery state from tag-bound platform evidence.

Live-proof records come only from a caller that authenticated those
observations and the approved scope. A common v2 capability plan is not that
approval. This module never authenticates raw JSON, contacts a provider,
publishes, or authorizes release. Ordinary CI and Release objects are not inputs.
"""
import re

from tools.release.release_metadata import RELEASE

SHA = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"[0-9a-f]{64}")
WEB_TARGETS = ("firebase", "itch")
DESKTOP_TARGETS = ("windows-x64", "macos-arm64", "linux-x64")


def matches(proof, identity):
    return isinstance(proof, dict) and all(proof.get(k) == v for k, v in identity.items())


def _required_targets(approved_scope, identity):
    """Validate the normalized shape; authentication is outside this module."""
    if not matches(approved_scope, identity):
        raise ValueError("Required targets must come from the exact approved release scope")
    purpose = approved_scope.get("purpose")
    targets = approved_scope.get("required_targets")
    if (not isinstance(targets, (tuple, list)) or not targets
            or not all(t in WEB_TARGETS + DESKTOP_TARGETS for t in targets)
            or len(set(targets)) != len(targets)
            or not set(WEB_TARGETS).issubset(targets)):
        raise ValueError("Approved scope is missing required Web surfaces or has invalid targets")
    if purpose == "web-only":
        if set(targets) != set(WEB_TARGETS):
            raise ValueError("Web-only scope cannot select desktop")
    elif purpose == "preview-web-exe":
        if "windows-x64" not in targets:
            raise ValueError("Web plus EXE scope requires Windows x64")
    elif purpose == "preview-multi":
        if not set(DESKTOP_TARGETS).intersection(targets):
            raise ValueError("Multi-platform Preview requires at least one approved desktop")
    else:
        raise ValueError("Unsupported approved release scope")
    return tuple(t for t in WEB_TARGETS + DESKTOP_TARGETS if t in targets)


def delivery_summary(*, tag, source_commit, source_tree, approved_scope,
                     qualification=None, receipts=None, verified_live=None):
    """Render only the required targets from a previously authenticated scope."""
    if (not isinstance(tag, str) or not re.fullmatch("v" + RELEASE, tag)
            or not isinstance(source_commit, str) or not SHA.fullmatch(source_commit)
            or not isinstance(source_tree, str) or not SHA.fullmatch(source_tree)
            or ("-pre." in tag and tag.rsplit(".", 1)[1] != source_commit[:8])):
        raise ValueError("Expected exact release tag, source commit and source tree")
    identity = dict(tag=tag, source_commit=source_commit, source_tree=source_tree)
    targets = _required_targets(approved_scope, identity)
    receipts = {} if receipts is None else receipts
    verified_live = {} if verified_live is None else verified_live
    if (not isinstance(receipts, dict) or not isinstance(verified_live, dict)
            or not set(receipts).issubset(targets) or not set(verified_live).issubset(targets)):
        raise ValueError("Expected platform evidence mappings")
    qualified = (matches(qualification, identity)
                 and qualification.get("status") == "qualified"
                 and isinstance(qualification.get("manifest_sha256"), str)
                 and DIGEST.fullmatch(qualification["manifest_sha256"]) is not None)
    bound = dict(identity, manifest_sha256=qualification["manifest_sha256"]) if qualified else None
    states = {}
    for target in targets:
        receipt = receipts.get(target)
        live = verified_live.get(target)
        if target in DESKTOP_TARGETS:
            state = "unavailable"
        elif qualification is not None and not qualified:
            state = "unverified"
        elif not qualified:
            state = "awaiting-qualification" if receipt is None and live is None else "unverified"
        else:
            target_identity = dict(bound, platform=target, provider=target)
            if not matches(receipt, target_identity):
                state = "awaiting-publication" if receipt is None and live is None else "unverified"
            elif receipt.get("status") == "failed":
                state = "failed"
            elif receipt.get("status") not in ("published", "processing"):
                state = "unverified"
            else:
                delivery_id = receipt.get("delivery_id")
                run_id = receipt.get("publication_run_id")
                attempt = receipt.get("publication_run_attempt")
                if (not isinstance(delivery_id, str) or not delivery_id.strip()
                        or type(run_id) is not int or run_id <= 0
                        or type(attempt) is not int or attempt <= 0):
                    state = "unverified"
                elif (receipt["status"] == "published"
                      and matches(live, dict(target_identity, delivery_id=delivery_id,
                                             publication_run_id=run_id,
                                             publication_run_attempt=attempt))
                      and type(live.get("publication_run_id")) is int
                      and type(live.get("publication_run_attempt")) is int
                      and live.get("status") == "live-playable"):
                    state = "delivered"
                elif live is not None:
                    state = "unverified"
                else:
                    state = "processing" if receipt["status"] == "processing" else "awaiting-live-check"
        states[target] = state
    delivered = sum(state == "delivered" for state in states.values())
    if delivered == len(states):
        overall = "delivered"
    elif delivered:
        overall = "partially-delivered"
    elif "failed" in states.values():
        overall = "failed"
    elif "unverified" in states.values():
        overall = "unverified"
    elif not qualified:
        overall = "tagged-only"
    else:
        overall = "qualifying"
    lines = [f"## Delivery status for {tag}", f"Overall: {overall}"]
    lines.extend(f"- {platform}: {state}" for platform, state in states.items())
    return "\n".join(lines) + "\n"
