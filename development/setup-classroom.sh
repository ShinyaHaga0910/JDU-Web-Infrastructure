#!/usr/bin/env bash
set -euo pipefail

if [[ "${1:-}" == student-check ]]; then
  if (( $# != 1 )); then
    printf 'Usage: bash setup-classroom.sh student-check\n' >&2
    exit 2
  fi

  # Look only in the signed-in AWS account. Each row is one function name.
  functions=$(aws lambda list-functions --region us-east-1 --no-cli-pager \
    --query 'Functions[?starts_with(FunctionName, `jdu-web-check-lab-`)].[FunctionName]' --output text)
  checkers=()
  while IFS= read -r name; do
    if [[ "$name" =~ ^jdu-web-check-lab-[a-z0-9-]{1,28}$ ]]; then
      checkers+=("$name")
    fi
  done <<< "$functions"
  case "${#checkers[@]}" in
    0) printf 'STUDENT_CHECK=no_checker\n'; exit 1 ;;
    1) checker=${checkers[0]} ;;
    *)
      printf 'STUDENT_CHECK=multiple_checkers\n'
      if [[ ! -t 0 ]]; then exit 1; fi
      PS3='Select a Lab by number: '
      select checker in "${checkers[@]}"; do
        if [[ -n "$checker" ]]; then break; fi
      done
      if [[ -z "${checker:-}" ]]; then exit 1; fi
      ;;
  esac

  result=$(mktemp)
  trap 'rm -f -- "$result"' EXIT
  metadata=$(aws lambda invoke --region us-east-1 --function-name "$checker" \
    --cli-binary-format raw-in-base64-out --payload '{"operation":"installation-check"}' \
    --cli-read-timeout 125 \
    --query '{StatusCode:StatusCode,FunctionError:FunctionError}' --output json --no-cli-pager "$result")
  python3 -B - "$metadata" "$result" <<'PY'
import json
import sys
from pathlib import Path

status = "function_error"
try:
    metadata = json.loads(sys.argv[1])
    if metadata.get("StatusCode") == 200 and not metadata.get("FunctionError"):
        response = json.loads(Path(sys.argv[2]).read_bytes())
        if response == {"status": "ready"}:
            status = "ready"
        elif response == {"status": "unavailable"}:
            status = "unavailable"
except (AttributeError, ValueError):
    pass
print(f"STUDENT_CHECK={status}")
sys.exit(0 if status == "ready" else 1)
PY
  exit
fi

# Published build artifacts replace the empty ref with their source commit.
ref=''
repo='https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure.git'
if [[ -z "$ref" ]]; then
  # Resolve main once so a push during setup cannot mix versions.
  source_ref=refs/heads/main
  if [[ "${1:-}" == student-update ]]; then source_ref=refs/tags/v1.2.3; fi
  head=$(git ls-remote --refs --exit-code "$repo" "$source_ref")
  ref=${head%%$'\t'*}
fi
[[ "$ref" =~ ^[a-f0-9]{40}$ ]]
if [[ "${1:-}" =~ ^portal-(setup|prepare|init|connect|enable|refresh|approve|teacher|classroom-teacher|secret)$ ]]; then
  portal_source=$(mktemp -d)
  trap 'rm -rf -- "$portal_source"' EXIT
  git -C "$portal_source" init -q
  git -C "$portal_source" remote add origin "$repo"
  git -C "$portal_source" config remote.origin.promisor true
  git -C "$portal_source" config remote.origin.partialclonefilter blob:none
  git -C "$portal_source" sparse-checkout set development/web_portal_poc development/01_roles/cyber_security/tools
  git -C "$portal_source" fetch -q --depth 1 --filter=blob:none origin "$ref"
  git -C "$portal_source" checkout -q --detach FETCH_HEAD
  if [[ "$1" =~ ^portal-(setup|prepare|init|enable|refresh|classroom-teacher)$ ]]; then
    npm --prefix "$portal_source/development/web_portal_poc/web" ci --omit=dev --no-audit --no-fund
  fi
  python3 -B "$portal_source/development/web_portal_poc/deploy_classroom_portal.py" "$@" --ref "$ref"
  exit
fi

url="https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/$ref/development/01_roles/cyber_security/tools/web_lab_bootstrap/classroom.py"
installer=$(mktemp)
trap 'rm -f -- "$installer"' EXIT

curl -q -fsS --proto '=https' "$url" -o "$installer"
python3 -B "$installer" "$@" --ref "$ref"
