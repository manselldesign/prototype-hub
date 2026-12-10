#!/bin/bash
# Auto-publish: every couple of minutes, publishes any ~/Projects folder that has a
# .auto-publish file, once its changes have stopped for 2 minutes.
# Uses the Mac's own GitHub sign-in (gh), so nothing else needs to hold your token.
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
OWNER="manselldesign"
SETTLE=120

for marker in "$HOME"/Projects/*/.auto-publish; do
  [ -e "$marker" ] || continue
  dir="$(dirname "$marker")"; name="$(basename "$dir")"
  cd "$dir" || continue
  [ -d .git ] || git init -q -b main

  changes="$(git status --porcelain)"
  ahead=0
  git rev-parse --verify -q origin/main >/dev/null && ahead="$(git rev-list --count origin/main..HEAD 2>/dev/null || echo 0)"
  has_origin=1; git remote get-url origin >/dev/null 2>&1 || has_origin=0
  [ -z "$changes" ] && [ "$ahead" = "0" ] && [ "$has_origin" = "1" ] && continue

  # Wait until the files have stopped changing, so half-finished edits never go live
  if [ -n "$changes" ]; then
    newest="$(git ls-files -m -o --exclude-standard -z | xargs -0 stat -f %m 2>/dev/null | sort -n | tail -1)"
    if [ -n "$newest" ] && [ $(( $(date +%s) - newest )) -lt $SETTLE ]; then continue; fi
  fi

  echo "$(date '+%Y-%m-%d %H:%M:%S') publishing $name"
  rm -f .git/index.lock .git/HEAD.lock
  if [ -x ./publish.sh ]; then
    ./publish.sh
  else
    gh auth switch -u "$OWNER" >/dev/null 2>&1 || true
    gh auth setup-git >/dev/null 2>&1 || true
    [ -e .nojekyll ] || touch .nojekyll
    git add -A
    git commit -q -m "Update $(date '+%Y-%m-%d %H:%M')" || true
    if [ "$has_origin" = "0" ]; then
      if gh repo view "$OWNER/$name" >/dev/null 2>&1; then
        git remote add origin "https://github.com/$OWNER/$name.git"
      else
        gh repo create "$OWNER/$name" --public --source . --remote origin
      fi
    fi
    git push -q -u origin main
    gh api "repos/$OWNER/$name/pages" >/dev/null 2>&1 || \
      gh api -X POST "repos/$OWNER/$name/pages" -f "source[branch]=main" -f "source[path]=/" >/dev/null
  fi
  echo "$(date '+%Y-%m-%d %H:%M:%S') done $name"
done
