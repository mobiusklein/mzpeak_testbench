#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/ProteoWizard/pwiz"
CLONE_DIR="${1:-pwiz_mzml}"

if [[ -d "$CLONE_DIR" ]]; then
    echo "Error: directory '$CLONE_DIR' already exists. Remove it or pass a different name as \$1." >&2
    exit 1
fi

echo "Cloning $REPO_URL (shallow, blobless) into '$CLONE_DIR' ..."
git clone \
    --no-checkout \
    --filter=blob:none \
    --depth=1 \
    "$REPO_URL" "$CLONE_DIR"

cd "$CLONE_DIR"

# no-cone mode allows wildcard/extension patterns (cone mode only handles directories)
git sparse-checkout init --no-cone

# Two patterns to catch files at any depth under vendor_readers
git sparse-checkout set \
    "pwiz/data/vendor_readers/*.mzML" \
    "pwiz/data/vendor_readers/**/*.mzML"

echo "Checking out sparse paths ..."
git checkout

echo "Done. Files checked out:"
/usr/bin/find . -name "*.mzML" | sort
