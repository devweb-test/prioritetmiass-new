#!/usr/bin/env bash
set -euo pipefail
site_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repository='devweb-test/prioritetmiass-new'
command -v gh >/dev/null || { echo 'Установите GitHub CLI (gh) и выполните gh auth login.'; exit 1; }
account="$(gh api user --jq .login)"
[[ "$account" == 'devweb-test' ]] || { echo "Нужен аккаунт devweb-test; сейчас подключён $account"; exit 1; }
python3 "$site_dir/scripts/verify.py"
if ! gh repo view "$repository" >/dev/null 2>&1; then
  gh repo create "$repository" --public --description 'Новый дизайн сайта производителя пожарной техники «Приоритет»'
fi
git -C "$site_dir" push -u origin main
if gh api "repos/$repository/pages" >/dev/null 2>&1; then
  gh api --method PUT "repos/$repository/pages" -f 'source[branch]=main' -f 'source[path]=/'
else
  gh api --method POST "repos/$repository/pages" -f 'source[branch]=main' -f 'source[path]=/'
fi
printf '\nСайт: https://devweb-test.github.io/prioritetmiass-new/\n'
