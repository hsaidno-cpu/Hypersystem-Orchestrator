#!/usr/bin/env python3
"""Validate HSO 360 graph structure and evidence invariants."""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_LEVELS = {0, 1, 2, 3}
ALLOWED_STATUS = {"VERIFIED", "IN_PROGRESS", "DEGRADED", "BLOCKED", "UNKNOWN"}
ALLOWED_NODE_KINDS = {
    "PLATFORM", "DOMAIN", "REPOSITORY", "SERVICE", "PLUGIN", "DATA",
    "CONTRACT", "POLICY", "COMPONENT",
}
ALLOWED_EDGE_KINDS = {"CONTAINS", "DEPENDS_ON", "USES", "ROUTES_TO", "RELATED_TO"}
ALLOWED_SOURCE_STATES = {"REFERENCE_ONLY", "NOT_LINKED", "LOCAL_DRAFT", "VERIFIED_SOURCE"}
ALLOWED_SNAPSHOT_MODES = {"DEMO_FIXTURE", "SOURCE_SNAPSHOT", "LIVE_READ_MODEL"}

def validate_graph_document(graph: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if graph.get("schema_version") != "1.0.0":
        errors.append("schema_version must be 1.0.0")
    if not isinstance(graph.get("graph_id"), str) or not graph["graph_id"].strip():
        errors.append("graph_id must be a non-empty string")

    snapshot = graph.get("snapshot")
    if not isinstance(snapshot, dict):
        errors.append("snapshot must be an object")
        snapshot = {}
    mode = snapshot.get("mode")
    if mode not in ALLOWED_SNAPSHOT_MODES:
        errors.append("snapshot.mode is invalid")
    if mode == "DEMO_FIXTURE" and snapshot.get("authoritative") is not False:
        errors.append("DEMO_FIXTURE must be non-authoritative")
    if mode == "SOURCE_SNAPSHOT":
        source_commit = snapshot.get("source_commit")
        if not isinstance(source_commit, str) or not re.fullmatch(r"[0-9a-f]{40}", source_commit):
            errors.append("SOURCE_SNAPSHOT requires a full source_commit SHA")

    nodes = graph.get("nodes")
    edges = graph.get("edges")
    if not isinstance(nodes, list):
        errors.append("nodes must be an array")
        nodes = []
    if not isinstance(edges, list):
        errors.append("edges must be an array")
        edges = []

    node_by_id: dict[str, dict[str, Any]] = {}
    for index, node in enumerate(nodes):
        if not isinstance(node, dict):
            errors.append(f"nodes[{index}] must be an object")
            continue
        node_id = node.get("id")
        if not isinstance(node_id, str) or not node_id.strip():
            errors.append(f"nodes[{index}].id must be a non-empty string")
            continue
        if node_id in node_by_id:
            errors.append(f"duplicate node id: {node_id}")
        node_by_id[node_id] = node

        if node.get("kind") not in ALLOWED_NODE_KINDS:
            errors.append(f"node {node_id} has invalid kind")
        if type(node.get("level")) is not int or node.get("level") not in ALLOWED_LEVELS:
            errors.append(f"node {node_id} has invalid level")
        if node.get("status") not in ALLOWED_STATUS:
            errors.append(f"node {node_id} has invalid status")
        if mode in {"DEMO_FIXTURE", "SOURCE_SNAPSHOT"} and node.get("status") != "UNKNOWN":
            errors.append(f"{mode} node {node_id} must remain UNKNOWN")
        if node.get("status") == "VERIFIED" and not node.get("evidence_ref"):
            errors.append(f"VERIFIED node {node_id} requires evidence_ref")

        position = node.get("position")
        if not isinstance(position, dict) or not all(
            isinstance(position.get(axis), (int, float))
            and math.isfinite(position[axis])
            for axis in ("x", "y", "z")
        ):
            errors.append(f"node {node_id} requires finite x/y/z coordinates")

        source = node.get("source")
        if not isinstance(source, dict) or source.get("state") not in ALLOWED_SOURCE_STATES:
            errors.append(f"node {node_id} has invalid source state")
        elif source.get("state") == "VERIFIED_SOURCE" and not source.get("ref"):
            errors.append(f"VERIFIED_SOURCE node {node_id} requires source.ref")

        attributes = node.get("attributes", {})
        if not isinstance(attributes, dict):
            errors.append(f"node {node_id} attributes must be an object")
        else:
            for key, value in attributes.items():
                if not isinstance(key, str) or not key.strip():
                    errors.append(f"node {node_id} has an invalid attribute key")
                if value is not None and not isinstance(value, (str, int, float, bool)):
                    errors.append(f"node {node_id} attribute {key} must be a scalar")
                if isinstance(value, float) and not math.isfinite(value):
                    errors.append(f"node {node_id} attribute {key} must be finite")

    for node_id, node in node_by_id.items():
        parent_id = node.get("parent_id")
        if parent_id is None:
            continue
        parent = node_by_id.get(parent_id)
        if parent is None:
            errors.append(f"node {node_id} references missing parent {parent_id}")
        elif type(node.get("level")) is int and type(parent.get("level")) is int:
            if parent["level"] >= node["level"]:
                errors.append(f"parent {parent_id} must be at a shallower level than {node_id}")

    edge_ids: set[str] = set()
    for index, edge in enumerate(edges):
        if not isinstance(edge, dict):
            errors.append(f"edges[{index}] must be an object")
            continue
        edge_id = edge.get("id")
        if not isinstance(edge_id, str) or not edge_id.strip():
            errors.append(f"edges[{index}].id must be a non-empty string")
            continue
        if edge_id in edge_ids:
            errors.append(f"duplicate edge id: {edge_id}")
        edge_ids.add(edge_id)
        if edge.get("from") not in node_by_id:
            errors.append(f"edge {edge_id} has missing source node")
        if edge.get("to") not in node_by_id:
            errors.append(f"edge {edge_id} has missing target node")
        if edge.get("from") == edge.get("to"):
            errors.append(f"edge {edge_id} cannot point to itself")
        if edge.get("kind") not in ALLOWED_EDGE_KINDS:
            errors.append(f"edge {edge_id} has invalid kind")
        if edge.get("evidence_status") not in {"VERIFIED", "UNKNOWN"}:
            errors.append(f"edge {edge_id} has invalid evidence_status")
        if edge.get("evidence_status") == "VERIFIED" and not edge.get("evidence_ref"):
            errors.append(f"VERIFIED edge {edge_id} requires evidence_ref")

    return errors

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "graph", nargs="?",
        default=str(ROOT / "apps/mission-control/src/lib/architecture/source-graph.json"),
    )
    args = parser.parse_args()
    path = Path(args.graph)
    try:
        graph = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"ERROR: unable to read graph: {error}")
        return 2
    errors = validate_graph_document(graph)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"PASS: {path} ({len(graph.get('nodes', []))} nodes, {len(graph.get('edges', []))} edges)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
