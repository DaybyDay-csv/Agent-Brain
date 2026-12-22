#!/usr/bin/env bash
# Pre-commit hook for Agent-Brain
# Runs gitleaks and basic syntax checks

set -euo pipefail

echo "🔍 Running pre-commit checks..."

# Check for gitleaks
if command -v gitleaks >/dev/null 2>&1; then
    echo "  Running gitleaks..."
    gitleaks detect --source . --redact --no-banner || {
        echo "❌ Gitleaks found potential secrets!"
        exit 1
    }
else
    echo "  ⚠️  gitleaks not installed, skipping secret scan"
fi

# Check shell scripts syntax
for f in bin/*.sh; do
    if [ -f "$f" ]; then
        bash -n "$f" || {
            echo "❌ Syntax error in $f"
            exit 1
        }
    fi
done

# Check Python syntax
for f in bin/*.py global/asistente/*.py; do
    if [ -f "$f" ]; then
        python3 -m py_compile "$f" || {
            echo "❌ Syntax error in $f"
            exit 1
        }
    fi
done

echo "✅ Pre-commit checks passed"
