#!/usr/bin/env python3
"""Send a few mock inbound messages to the HTTP intake endpoint."""

from __future__ import annotations

import argparse
import json
from typing import Any

import httpx


def build_messages() -> list[dict[str, Any]]:
    return [
        {
            "source_label": "email",
            "correlation_key": "mock-001-broken-tap",
            "upstream_message_id": "email-001",
            "upstream_thread_id": "thread-broken-tap-001",
            "subject": "Kitchen tap is broken",
            "body": (
                "Hi, the kitchen tap in Apt 14B is leaking badly and the handle snapped. "
                "Please send a plumber today if possible."
            ),
            "sender_hints": {
                "display_name": "Eoin Byrne",
                "email": "eoin.byrne@example.com",
            },
            "to_recipients": ["support@lette.local"],
            "property_external_id_hint": "prop_001",
        },
        {
            "source_label": "email",
            "correlation_key": "mock-002-heating",
            "upstream_message_id": "email-002",
            "upstream_thread_id": "thread-heating-001",
            "subject": "No heating since last night",
            "body": "Heating is still not working in Apt 22A. It is very cold here with a baby in the flat.",
            "sender_hints": {
                "display_name": "Emer Crowley",
                "email": "emer.crowley@example.com",
            },
            "to_recipients": ["support@lette.local"],
            "property_external_id_hint": "prop_002",
        },
        {
            "source_label": "portal",
            "correlation_key": "mock-003-wifi",
            "upstream_message_id": "portal-003",
            "upstream_thread_id": "thread-wifi-001",
            "subject": "WiFi details",
            "body": "Can you send me the WiFi password for the building common areas?",
            "sender_hints": {
                "display_name": "Tenant Apt 12C",
            },
            "to_recipients": ["support@lette.local"],
            "property_external_id_hint": "prop_001",
        },
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Send mock inbound messages to Lette intake API.")
    parser.add_argument(
        "--base-url",
        default="http://localhost:8000",
        help="Base URL for backend API (default: http://localhost:8000)",
    )
    args = parser.parse_args()

    endpoint = f"{args.base_url.rstrip('/')}/api/v1/ingest/messages"
    payloads = build_messages()

    with httpx.Client(timeout=20.0) as client:
        for index, payload in enumerate(payloads, start=1):
            response = client.post(endpoint, json=payload)
            try:
                body = response.json()
            except json.JSONDecodeError:
                body = {"raw": response.text}
            print(
                f"[{index}] status={response.status_code} "
                f"intake_status={body.get('intake_status')} "
                f"thread_id={body.get('thread_id')} "
                f"canonical_message_id={body.get('canonical_message_id')}"
            )


if __name__ == "__main__":
    main()
