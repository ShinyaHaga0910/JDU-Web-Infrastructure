#!/usr/bin/env bash
set -euo pipefail

student_language_file="$HOME/.local/share/jdu-web-classroom/update-language"
selected_language=''
if [[ "${1:-}" == student-update && $# -eq 1 && -t 0 ]]; then
  printf '%s\n' '' 'JDU WEB INFRASTRUCTURE' '' 'Choose your language' \
    'Enter one number from 1 to 4, then press Enter.' '' \
    '[1] English' '[2] Japanese' '[3] Русский' '[4] O‘zbekcha' >&2
  while [[ -z "$selected_language" ]]; do
    if ! read -r -p '  Enter your number (1-4): ' number; then exit 2; fi
    case "$number" in
      1) selected_language=en ;;
      2) selected_language=ja ;;
      3) selected_language=ru ;;
      4) selected_language=uz ;;
      *) printf '  Please enter 1, 2, 3, or 4.\n' >&2 ;;
    esac
  done
  set -- "$@" --lang "$selected_language"
fi

if [[ "${1:-}" == student-check ]]; then
  shift
  lang=''
  portal_url=''
  while (( $# )); do
    case "$1" in
      --lang) lang=${2:-};;
      --portal-url) portal_url=${2:-};;
      *) printf 'Usage: bash setup-classroom.sh student-check [--lang en|ja|ru|uz] [--portal-url URL]\n' >&2; exit 2 ;;
    esac
    if [[ -z "${2:-}" ]]; then
      printf 'Missing value for %s\n' "$1" >&2
      exit 2
    fi
    shift 2
  done
  if [[ -n "$portal_url" ]]; then
    portal_pattern='^(https://[a-z0-9]{10,64}\.[a-z0-9]{2,16}\.lambda-web\.us-east-1\.on\.aws)(/(checks|link))?/?(\?lang=(ja|ru|uz))?$'
    if [[ ! "$portal_url" =~ $portal_pattern ]]; then
      printf 'Use the grading portal URL provided by your teacher.\n' >&2
      exit 2
    fi
    portal_origin=${BASH_REMATCH[1]}
    lang=${lang:-${BASH_REMATCH[5]:-}}
  fi
  if [[ -z "$lang" && -t 0 && -f "$student_language_file" && ! -L "$student_language_file" ]] &&
      IFS= read -r saved_language < "$student_language_file" &&
      [[ "$saved_language" =~ ^(en|ja|ru|uz)$ ]]; then
    lang=$saved_language
  fi
  lang=${lang:-ja}
  case "$lang" in
    en)
      portal_hint='Open the grading page shared by your teacher in the LMS.'
      link_hint='Sign in with your school Google account. If your Lab is not linked, the initial registration page will open.'
      setup_hint='Check your student Learner Lab. If initial setup is incomplete, run student with the enrollment code shared by your teacher.'
      select_hint='Choose your Lab by number > '
      ;;
    ja)
      portal_hint='LMSで教師から案内された採点ページを開いてください。'
      link_hint='学校のGoogleアカウントでログインします。Lab未連携の場合は「初回登録」が表示されます。'
      setup_hint='学生用Learner Labを確認してください。初回構築が途中なら、教師の共通登録コードで student を実行して完了してください。'
      select_hint='Labを番号で選んでください > '
      ;;
    ru)
      portal_hint='Откройте страницу оценивания по ссылке от преподавателя в LMS.'
      link_hint='Войдите в школьный аккаунт Google. Если Lab не привязана, откроется страница первичной регистрации.'
      setup_hint='Проверьте студенческий Learner Lab. Если настройка не завершена, выполните student с общим кодом от преподавателя.'
      select_hint='Выберите Lab по номеру > '
      ;;
    uz)
      portal_hint='LMS’da o‘qituvchi bergan havola orqali baholash sahifasini oching.'
      link_hint='Universitet Google hisobingiz bilan kiring. Lab bog‘lanmagan bo‘lsa, birinchi ro‘yxatdan o‘tish sahifasi ochiladi.'
      setup_hint='Talaba Learner Lab muhitini tekshiring. Dastlabki sozlash tugallanmagan bo‘lsa, o‘qituvchi bergan umumiy kod bilan student buyrug‘ini bajaring.'
      select_hint='Lab muhitini raqam orqali tanlang > '
      ;;
    *) printf 'Choose en, ja, ru or uz for --lang.\n' >&2; exit 2 ;;
  esac
  if [[ -n "$portal_url" ]]; then
    if [[ "$lang" == en ]]; then
      # The grading website supports Japanese, Russian, and Uzbek.
      printf '%s/checks\n' "$portal_origin" >&2
    else
      printf '%s/checks?lang=%s\n' "$portal_origin" "$lang" >&2
    fi
  else
    printf '%s\n' "$portal_hint" >&2
  fi
  printf '%s\n' "$link_hint" >&2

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
    0) printf 'STUDENT_CHECK=no_checker\n'; printf '%s\n' "$setup_hint" >&2; exit 1 ;;
    1) checker=${checkers[0]} ;;
    *)
      printf 'STUDENT_CHECK=multiple_checkers\n'
      if [[ ! -t 0 ]]; then exit 1; fi
      PS3=$select_hint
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
  # Resolve once. For annotated tags the raw file URL needs the commit, not the tag object.
  source_ref=refs/heads/main
  if [[ "${1:-}" == student-update ]]; then source_ref=refs/tags/v1.2.6; fi
  head=$(git ls-remote --exit-code "$repo" "$source_ref" "$source_ref^{}")
  while IFS=$'\t' read -r sha name; do
    if [[ "$name" == "$source_ref^{}" ]]; then
      ref=$sha
      break
    elif [[ "$name" == "$source_ref" ]]; then
      ref=$sha
    fi
  done <<< "$head"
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

# The classroom command runs student-check in a separate shell after a successful update.
if [[ -n "$selected_language" ]] && language_temp=$(mktemp "$student_language_file.XXXXXX"); then
  if ! { printf '%s\n' "$selected_language" > "$language_temp" && mv -fT -- "$language_temp" "$student_language_file"; }; then
    rm -f -- "$language_temp"
  fi
fi
