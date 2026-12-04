# TODO Example Configuration

This example demonstrates building the TODO frontend and backend plugins from the Backstage Community Plugins repository for RHDH 2.1.

## Table of Contents

- [TODO Example Configuration](#todo-example-configuration)
  - [Table of Contents](#table-of-contents)
  - [Overview](#overview)
  - [Example Config Directory Structure](#example-config-directory-structure)
    - [Configuration Files](#configuration-files)
  - [Quick Start](#quick-start)
    - [Container Execution (Recommended)](#container-execution-recommended)
    - [Local Development](#local-development)
  - [Expected Output](#expected-output)
  - [Publishing the package](#publishing-the-package)
  - [Package Verification](#package-verification)
    - [Testing with RHDH Local](#testing-with-rhdh-local)
      - [Prerequisites](#prerequisites)
      - [Step 1: Configure Dynamic Plugins](#step-1-configure-dynamic-plugins)
      - [Step 2: Import a Catalog Entity](#step-2-import-a-catalog-entity)
      - [Step 3: Start RHDH Local](#step-3-start-rhdh-local)
      - [Step 4: Verify the Plugin](#step-4-verify-the-plugin)
      - [Step 5: Clean Up](#step-5-clean-up)
  - [Next Steps](#next-steps)

## Overview

This example builds both the frontend and backend TODO plugins from the Backstage Community Plugins repository. The frontend export uses the Backstage New Frontend System.

## Example Config Directory Structure

```bash
example-config-todo/
├── plugins-list.yaml  # List of plugins to build
└── source.json        # Source repository configuration
```

### Configuration Files

- **`source.json`**: Specifies the Backstage Community Plugins repository and git reference to clone from. The `repo-ref` field is optional; when omitted, the repository's default branch is used. The `workspace-path` field can also be set here instead of using `--workspace-path`.
- **`plugins-list.yaml`**: Lists the path to the TODO frontend and backend plugins to build with respect to the workspace path

## Quick Start

### Container Execution (Recommended)

From the repository root, run:

```bash
podman run --rm -it \
  --device /dev/fuse \
  -v ./examples/example-config-todo:/config:z \
  -v ./outputs:/outputs:z \
  quay.io/rhdh-community/dynamic-plugins-factory:2.1
```

This example's `source.json` pins a tested Community Plugins commit. If you omit `repo-ref` from your own configuration, the factory uses the repository's default branch.

### Local Development

From the repository root, run:

```bash
python -m src.rhdh_dynamic_plugin_factory \
  --config-dir ./examples/example-config-todo \
  --repo-path ./source \
  --output-dir ./outputs
```

Or using CLI args instead of `source.json`:

```bash
python -m src.rhdh_dynamic_plugin_factory \
  --source-repo https://github.com/backstage/community-plugins \
  --source-ref 30d41d076219242a62e7f997dc9190f7b5f21f60 \
  --config-dir ./examples/example-config-todo \
  --repo-path ./source \
  --workspace-path workspaces/todo \
  --output-dir ./outputs
```

This will do the following:

1. The factory clones the Backstage Community Plugins repository to `./source`
2. Dependencies are installed in the TODO workspace
3. Both frontend and backend plugins are exported and packaged using the RHDH CLI with no additional arguments in `plugins-list.yaml`
4. Plugin tarballs and integrity files are created in `./outputs`

## Expected Output

After successful execution, you'll find these files in `./outputs`:

```bash
outputs/
├── backstage-community-plugin-todo-dynamic-X.Y.Z.tgz
├── backstage-community-plugin-todo-dynamic-X.Y.Z.tgz.integrity
├── backstage-community-plugin-todo-backend-dynamic-X.Y.Z.tgz
└── backstage-community-plugin-todo-backend-dynamic-X.Y.Z.tgz.integrity
```

Note: Version numbers may vary depending on the plugin versions in the source repository.

## Publishing the package

If you want to publish the package, you will need to add a `--push-image` argument and provide the following environmental variables in the `/config/.env` file:

```bash
REGISTRY_URL="quay.io"
REGISTRY_USERNAME="your-username"
REGISTRY_PASSWORD="your-password" 
REGISTRY_NAMESPACE="your-namespace"
REGISTRY_INSECURE="false"
```

## Package Verification

### Testing with RHDH Local

You can verify the plugins work correctly by installing them in an RHDH instance. Here's how to test with [RHDH Local](https://github.com/redhat-developer/rhdh-local):

#### Prerequisites

- [RHDH Local](https://github.com/redhat-developer/rhdh-local) repository cloned
- [Podman](https://podman.io/) installed
- Plugins built and published to a container registry

#### Step 1: Configure Dynamic Plugins

Create a `dynamic-plugins.override.yaml` file in the RHDH Local config directory:

```yaml
includes:
  - dynamic-plugins.default.yaml
plugins:
  - package: oci://quay.io/{REGISTRY_NAMESPACE}/backstage-community-plugin-todo:{TODO_VERSION}
    enabled: true
  - package: oci://quay.io/{REGISTRY_NAMESPACE}/backstage-community-plugin-todo-backend:{TODO_BACKEND_VERSION}
    enabled: true
```

Replace `{REGISTRY_NAMESPACE}` and the version placeholders with the namespace and plugin versions used when publishing. Each image contains one plugin, so RHDH detects the plugin path from its OCI metadata. The TODO frontend registers its entity tab through its New Frontend System extension.

**Note**: If you pushed to a private repository, make it public or configure Podman credentials.

#### Step 2: Import a Catalog Entity

Create or edit `config/app-config/app-config.local.yaml` to import the Backstage repository:

```yaml
catalog:
  locations:
    - type: url
      target: https://github.com/backstage/backstage/blob/master/catalog-info.yaml
      rules: 
        - allow: [Component]
```

#### Step 3: Start RHDH Local

```bash
podman compose up -d
```

#### Step 4: Verify the Plugin

1. Open your browser to <http://localhost:7007>
2. Navigate to the Backstage component located at <http://localhost:7007/catalog/default/component/backstage>
3. Click on the **Todo** tab
4. You should see a table containing all `TODO` comments from the Backstage source code

#### Step 5: Clean Up

```bash
podman compose down --volumes
```

## Next Steps

- Try the [GitLab example](../example-config-gitlab/) to learn about overlays
- Try the [Toolbox example](../example-config-toolbox/) to learn about patches and backend modules
- Read the [main README](../../README.md) for more configuration options
