#!/usr/bin/env bash
# Post-merge hook for Agent-Brain
# Reminds to run doctor after sync

echo "🔄 Post-merge: Run 'python3 bin/doctor.py' to verify repository state"
echo "   If projects were added, update global/PORTFOLIO.md and commit"
