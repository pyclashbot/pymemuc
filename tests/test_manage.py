"""Tests for VM management helpers."""
# ruff: noqa: PT009

from __future__ import annotations

import unittest

from pymemuc import PyMemuc
from pymemuc._manage import _MULTI_ARG_CONFIG_KEYS, set_configuration_vm


class FakeMemuc(PyMemuc):
    """Minimal PyMemuc test double that records generated memuc commands."""

    def __init__(self) -> None:
        """Create a fake command runner."""
        self.commands: list[list[str]] = []

    def memuc_run(self, command: list[str]) -> tuple[int, str]:
        """Record the command and report a successful memuc invocation."""
        self.commands.append(command)
        return 0, "SUCCESS: setconfig finished.\n"


class SetConfigurationVmTests(unittest.TestCase):
    """Tests for set_configuration_vm command generation."""

    def test_multi_arg_config_keys_are_exactly_custom_resolution_and_geometry(self) -> None:
        """The split whitelist must not gain or lose keys by accident."""
        self.assertEqual(_MULTI_ARG_CONFIG_KEYS, frozenset({"custom_resolution", "geometry"}))

    def test_custom_resolution_is_passed_as_three_memuc_arguments(self) -> None:
        """The custom_resolution value must not be passed as one quoted value."""
        memuc = FakeMemuc()

        result = set_configuration_vm(
            memuc,
            "custom_resolution",
            "270 480 120",
            vm_index=0,
        )

        self.assertTrue(result)
        self.assertEqual(
            memuc.commands,
            [["-i", "0", "setconfigex", "custom_resolution", "270", "480", "120"]],
        )

    def test_geometry_is_passed_as_four_memuc_arguments(self) -> None:
        """The geometry value must not be passed as one quoted value."""
        memuc = FakeMemuc()

        set_configuration_vm(memuc, "geometry", "x y w h", vm_index=0)

        self.assertEqual(
            memuc.commands,
            [["-i", "0", "setconfigex", "geometry", "x", "y", "w", "h"]],
        )

    def test_single_value_config_preserves_spaces_as_one_argument(self) -> None:
        """Single-value config keys should continue preserving spaces."""
        memuc = FakeMemuc()

        set_configuration_vm(memuc, "name", "My VM", vm_name="phone")

        self.assertEqual(
            memuc.commands,
            [["-n", "phone", "setconfigex", "name", "My VM"]],
        )

    def test_windows_picturepath_with_spaces_is_one_argument(self) -> None:
        """A Windows path containing spaces must stay a single argv entry."""
        memuc = FakeMemuc()

        set_configuration_vm(memuc, "picturepath", r"C:\Users\John Doe\Pictures", vm_name="phone")

        self.assertEqual(
            memuc.commands,
            [["-n", "phone", "setconfigex", "picturepath", r"C:\Users\John Doe\Pictures"]],
        )

    def test_empty_value_for_other_key_is_passed_as_one_empty_argument(self) -> None:
        """Behaviour change: empty values for other keys are now passed verbatim, not dropped."""
        memuc = FakeMemuc()

        set_configuration_vm(memuc, "name", "", vm_name="phone")

        self.assertEqual(
            memuc.commands,
            [["-n", "phone", "setconfigex", "name", ""]],
        )


if __name__ == "__main__":
    unittest.main()
