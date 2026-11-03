"""Verify the effective table export policy sent by the pinned Streamlit runtime."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_project_configuration_disables_native_table_export_in_client_message() -> None:
    # A fresh process reads project TOML without the parent test suite's config cache.
    environment = os.environ.copy()
    environment.pop("STREAMLIT_CLIENT_DISABLE_DATA_EXPORT", None)
    probe = subprocess.run(
        [
            sys.executable,
            "-c",
            "import json; "
            "from streamlit import config; "
            "from streamlit.proto.NewSession_pb2 import Config; "
            "from streamlit.runtime.app_session import _populate_config_msg; "
            "message = Config(); _populate_config_msg(message); "
            "print(json.dumps({'disabled': message.disable_data_export, "
            "'toolbar': config.get_option('client.toolbarMode'), "
            "'upload_mib': config.get_option('server.maxUploadSize')}))",
        ],
        cwd=PROJECT_ROOT,
        env=environment,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert json.loads(probe.stdout) == {
        "disabled": True,
        "toolbar": "minimal",
        "upload_mib": 2,
    }
