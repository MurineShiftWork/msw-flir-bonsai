"""The flir_bonsai claim on camera group settings."""

from __future__ import annotations

import pytest
from msw_plugin_api.sections import ClaimSet
from pydantic import ValidationError

from msw_flir_bonsai.config import CLAIMS, FlirSettings
from msw_flir_bonsai.probe import DRIVERS


def _machine(settings: dict, backend: str = "flir_bonsai") -> dict:
    group = {"name": "flir", "backend": backend, "settings": settings, "units": []}
    return {"devices": {"cams": {"type": "cameras", "groups": [group]}}}


def test_claim_finds_flir_groups_only():
    claims = ClaimSet.build(CLAIMS)
    keys = ("devices", "cams", "groups", "0", "settings")
    assert claims.find(_machine({}), keys)
    assert not claims.find(_machine({}, backend="rce"), keys)


def test_settings_as_migrated_validate():
    s = FlirSettings.model_validate(
        {"driver": "flycap", "bonsai_exe": "${paths.bonsai_exe}"}
    )
    assert (s.driver, s.n_cameras, s.workflow) == ("flycap", 1, None)


def test_drivers_match_the_probe():
    assert set(FlirSettings.model_fields["driver"].annotation.__args__) == set(DRIVERS)


@pytest.mark.parametrize(
    "bad",
    [
        {"driver": "usb"},
        {"workflow": "run-flir-nothing"},
        {"n_cameras": 0},
        {"fps": 60},
    ],
)
def test_bad_settings_are_refused(bad):
    with pytest.raises(ValidationError):
        FlirSettings.model_validate(bad)


def test_bundled_workflow_is_accepted():
    assert FlirSettings(workflow="run-flir-spinnaker-1cam").workflow
