# Roadie Argo CD Example Configuration

This example exports three Argo CD packages from the [Roadie Backstage plugins](https://github.com/RoadieHQ/roadie-backstage-plugins) monorepo. It replaces the AWS ECS example as the demonstration of a repository-root Yarn workspace containing plugins in nested directories.

The pinned source ref and plugin paths come from the [RHDH 2.1 Roadie overlay](https://github.com/redhat-developer/rhdh-plugin-export-overlays/tree/release-2.1/workspaces/roadie-backstage-plugins). The example selects only the Argo CD packages from that workspace.

## Layout

```text
example-config-roadie/
├── backstage.json
├── source.json
├── plugins-list.yaml
└── patches/
    ├── 1-avoid-double-wildcards.patch
    └── 1-disable-script-to-avoid-node-24-native-build-errors.patch
```

`source.json` sets `workspace-path` to `.` because the Roadie repository root is the Yarn workspace. The three packages live under `plugins/backend/`, `plugins/frontend/`, and `plugins/scaffolder-actions/`, respectively. The scaffolder module embeds `@roadiehq/backstage-plugin-argo-cd-backend`, following the release 2.1 overlay configuration.

The first patch replaces Yarn's `plugins/**` workspace glob with `plugins/*` and `plugins/*/*`. This keeps the nested plugin packages discoverable without treating their generated export directories as extra workspaces. The second patch disables install scripts to avoid Node 24 native build failures. Both patches are applied at the repository root before installation. `backstage.json` sets the RHDH 2.1 compatibility version to `1.54.9`.

## Run

From the factory repository root:

```bash
podman run --rm -it \
  --device /dev/fuse \
  -v ./examples/example-config-roadie:/config:z \
  -v ./source:/source:z \
  -v ./outputs:/outputs:z \
  quay.io/rhdh-community/dynamic-plugins-factory:2.1
```

For local development:

```bash
python -m src.rhdh_dynamic_plugin_factory \
  --config-dir ./examples/example-config-roadie \
  --repo-path ./source \
  --output-dir ./outputs
```

The output directory should contain one `.tgz` and one `.tgz.integrity` file for each of the Argo CD frontend, backend, and scaffolder module packages. See the [GitLab example](../example-config-gitlab/) for source overlays and the [multi-workspace example](../example-config-multi-workspace/) for a repository containing multiple independent Yarn workspaces.
