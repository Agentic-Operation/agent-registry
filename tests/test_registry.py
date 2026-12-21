import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote

import pytest

REG = Path(__file__).resolve().parents[1] / "src" / "registry" / "registry.py"
SKILL_ID = "dea:information-system-function-insight-generation"
EXT_NS = "https://github.com/technehub-labs/dea-catalog-agent-foundry/extensions/"


def _conformance_checkout():
    """Locate the agent-conformance checkout providing the re-based card_validate."""
    candidates = [
        os.environ.get("AGENT_CONFORMANCE"),
        Path(__file__).resolve().parents[2] / "agent-conformance",
        Path(__file__).resolve().parents[2] / "github__Agentic-Operation__agent-conformance",
    ]
    for candidate in candidates:
        if candidate and (Path(candidate) / "validators" / "card_validate.py").is_file():
            return str(candidate)
    raise RuntimeError("agent-conformance checkout not found; set AGENT_CONFORMANCE")


CONF = _conformance_checkout()


def _card():
    """Self-contained OpenDEA-referenced card fixture (AO-ATP-004 I-0).

    Replaces the previous network fetch of the worked example card: the test no
    longer depends on agent-discovery-card@main, and the fixture satisfies the
    re-based card_validate rules (OpenDEA skill id + catalog_ref block, OpenDEA
    extension namespace, environment-instances for Cross-Environment mobility,
    CID + integrity_wrapper for the verify endpoint).
    """
    return {
        "id": "loyalty-management-agent-v1-card",
        "name": "Loyalty Management Agent",
        "description": "OpenDEA-referenced test fixture card",
        "version": "1.0.0",
        "uuid": "9e3b2f5d-1111-4111-8111-111111111111",
        "url": "https://agents.example.com/loyalty",
        "provider": {"organization": "loyalty-platform-team"},
        "classification": {"autonomy_level": "L2", "agency_class": "Agentic AI",
                           "mobility": "Cross-Environment", "oda_relationship": "Standalone"},
        "capabilities": {},
        "authentication": {},
        "defaultInputModes": ["application/json"],
        "defaultOutputModes": ["application/json"],
        "skills": [{
            "id": SKILL_ID,
            "name": "insight",
            "description": "d",
            "bound_core_task": "Member lifecycle orchestration",
            "catalog_ref": {
                "catalog": "dea-catalog-system-functions",
                "pinned_version": "1.3",
                "entity_id": SKILL_ID,
                "lifecycle_status": "planned",
                "role": "skill",
            },
        }],
        "impactRadius": "low",
        "deploymentStatus": "approved",
        "lastUpdated": "2026-12-21T00:00:00Z",
        "spec443_profile_ref": "https://example.com/profiles/loyalty.json",
        "content_identifier_cid": "sha256:" + "a" * 64,
        "integrity_wrapper": {"signature_type": "keyless",
                              "issuer": "https://issuer.example.com",
                              "transparency_log": "https://rekor.example.com"},
        "extensions": [{
            "uri": EXT_NS + "environment-instances/v1",
            "params": {"environments": [
                {"environment": "dev", "instance_id": "i-dev"},
                {"environment": "stage", "instance_id": "i-stage"},
                {"environment": "prod", "instance_id": "i-prod"},
            ]},
        }],
    }


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    store = tmp_path_factory.mktemp("store") / "cards.json"
    env = dict(os.environ, AGENT_CONFORMANCE=CONF)
    proc = subprocess.Popen([sys.executable, str(REG), "--port", "8499", "--store", str(store)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    time.sleep(1)
    yield "http://localhost:8499"
    proc.terminate()


def post(url, obj):
    req = urllib.request.Request(url, data=json.dumps(obj).encode(), headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(req)


def test_register_search_verify_environments(server):
    card = _card()
    r = post(f"{server}/v1/cards", card)
    assert r.status == 201
    with urllib.request.urlopen(f"{server}/v1/cards?skill_id={quote(SKILL_ID)}") as r:
        hits = json.loads(r.read())
    assert len(hits) == 1 and hits[0]["id"] == card["id"]
    r = post(f"{server}/v1/cards/{card['id']}/verify", {})
    assert json.loads(r.read())["verified"] is True
    with urllib.request.urlopen(f"{server}/v1/cards/{card['id']}/environments") as r:
        envs = json.loads(r.read())
    assert {e["environment"] for e in envs} == {"dev", "stage", "prod"}


def test_register_rejects_legacy_shaped_skill_id(server):
    card = _card()
    card["skills"][0]["id"] = "legacy-skill-3015"
    card["skills"][0]["catalog_ref"]["entity_id"] = "legacy-skill-3015"
    with pytest.raises(urllib.error.HTTPError) as exc:
        post(f"{server}/v1/cards", card)
    assert exc.value.code == 422
    body = json.loads(exc.value.read())
    assert any("OpenDEA entity id" in v for v in body["violations"])
