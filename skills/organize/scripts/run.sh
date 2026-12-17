#!/bin/sh
set -eu
cd_to=$(CDPATH='' cd -P "$(dirname "$0")" && pwd)
case "${1:-}" in
  notes|collection|study|archive) entry=$1; shift ;;
  *) echo 'Choose one of notes, collection, study, archive' >&2; exit 2 ;;
esac
try_python() {
  if "$@" -I -B -c 'import sys; sys.exit(sys.version_info < (3,10))' </dev/null 2>/dev/null; then
    return 0
  fi
  return 1
}
if [ -n "${MY_SKILLS_PYTHON:-}" ]; then
  if try_python "$MY_SKILLS_PYTHON"; then
    exec "$MY_SKILLS_PYTHON" -B -X utf8 "$cd_to/$entry.py" "$@"
  fi
else
  for py in python3 python; do
    if try_python "$py"; then
      exec "$py" -B -X utf8 "$cd_to/$entry.py" "$@"
    fi
  done
fi
echo 'Python 3.10+ required. Set MY_SKILLS_PYTHON to an interpreter path.' >&2
exit 1
