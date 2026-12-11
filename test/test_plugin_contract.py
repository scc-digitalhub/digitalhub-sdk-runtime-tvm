# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

import pytest
from digitalhub.factory.registry import registry
from digitalhub.utils.exceptions import BuilderError
from plugin_contract import check_plugin_package

from digitalhub_runtime_tvm.entities._commons.enums import EntityKinds


def test_runtime_honours_the_plugin_contract() -> None:
    check_plugin_package("digitalhub_runtime_tvm", kinds=EntityKinds)


@pytest.mark.parametrize("kind", list(EntityKinds))
def test_tvm_kinds_have_no_runtime_in_the_sdk(kind) -> None:
    with pytest.raises(BuilderError, match="its runs execute only in Core"):
        registry.get_runtime_builder(kind.value)
