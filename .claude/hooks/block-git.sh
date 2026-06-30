#!/bin/bash
# Read the incoming tool execution payload from Claude Code
INPUT=$(cat)
COMMAND=$(echo "$INPUT" | jq -r '.tool_input.command')

# Define the regex pattern of strings you want blocked
DANGEROUS_PATTERNS=("git push" "git commit" "git add" "git reset" "git checkout" "git clean")

for pattern in "${DANGEROUS_PATTERNS[@]}"; do
  if echo "$COMMAND" | grep -q "$pattern"; then
    echo "BLOCKED: The system administrator has restricted access to '$pattern'." >&2
    exit 2 # An exit code of 2 forcefully halts execution inside Claude
  fi
done
exit 0
