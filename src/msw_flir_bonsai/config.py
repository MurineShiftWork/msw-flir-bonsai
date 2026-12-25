"""The flir_bonsai backend's claim on its camera group settings.

A camera device holds one group per backend; this package claims the ``settings``
of the groups whose ``backend`` is ``flir_bonsai``, so msw-io validates them when
the config loads instead of the backend refusing them at setup. The keys are the
ones :func:`msw_flir_bonsai.msw.parse_settings` reads; ``bonsai_exe`` is a host
path, normally a ``${paths.bonsai_exe}`` placeholder the host file fills at bind.

Import-light: the entry point loads this module during config discovery.
"""

from __future__ import annotations

from typing import Literal

from msw_plugin_api.sections import SectionClaim
from pydantic import BaseModel, ConfigDict, PositiveInt, field_validator

from msw_flir_bonsai.bonsai_workflows import workflow_path


class FlirSettings(BaseModel):
    """Settings of a flir_bonsai camera group."""

    model_config = ConfigDict(extra="forbid")

    driver: Literal["flycap", "spinnaker"] = "flycap"
    bonsai_exe: str | None = None
    workflow: str | None = None
    n_cameras: PositiveInt = 1

    @field_validator("workflow")
    @classmethod
    def _bundled(cls, value: str | None) -> str | None:
        if value:
            try:
                workflow_path(value)
            except FileNotFoundError as exc:  # names the bundled workflows
                raise ValueError(str(exc)) from None
        return value


CLAIMS = (
    SectionClaim(
        "devices.*[type=cameras].groups.*[backend=flir_bonsai].settings",
        FlirSettings,
    ),
)
"""Registered under ``msw.config_sections``."""
