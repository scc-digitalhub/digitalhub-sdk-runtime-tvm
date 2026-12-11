# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from digitalhub.plugins import TaskSpecFunction
from pydantic import ConfigDict


class TaskSpecTvm(TaskSpecFunction):
    """TVM task specifications."""

    # Older snapshots can also contain run options.
    model_config = ConfigDict(extra="ignore")
