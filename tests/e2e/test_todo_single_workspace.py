"""
E2E tests for the TODO single-workspace example.

Runs the factory container with the todo fixture config and validates that
both frontend and backend plugins are built successfully.
"""

import json
import tarfile

import pytest

from .conftest import (
    FIXTURES_DIR,
    ContainerResult,
    PluginBuildTests,
    find_outputs_for_plugin,
    get_output_tgz_files,
    parse_plugins_from_config,
)

TODO_CONFIG_DIR = FIXTURES_DIR / "todo" / "config"


@pytest.fixture(scope="class")
def container_result(run_factory_container) -> ContainerResult:
    """Run the factory container once for the todo fixture; shared by the class."""
    return run_factory_container(TODO_CONFIG_DIR)


@pytest.fixture(scope="class")
def expected_plugins() -> list[str]:
    """Plugin paths parsed from the todo fixture's plugins-list.yaml."""
    return parse_plugins_from_config(TODO_CONFIG_DIR)


@pytest.mark.e2e
class TestTodoSingleWorkspace(PluginBuildTests):
    """Validate a full container run of the TODO single-workspace example."""

    def test_frontend_archive_contains_nfs_entry(self, container_result: ContainerResult) -> None:
        archives = find_outputs_for_plugin("plugins/todo", get_output_tgz_files(container_result.output_dir))
        assert len(archives) == 1, f"Expected one TODO frontend archive, got {archives}"

        with tarfile.open(archives[0], "r:gz") as archive:
            names = set(archive.getnames())
            assert "package/dist/remoteEntry.js" in names
            assert not any("dist-scalprum" in name for name in names)

            package_json = archive.extractfile("package/package.json")
            assert package_json is not None
            package = json.load(package_json)
            assert package.get("backstage", {}).get("features")
