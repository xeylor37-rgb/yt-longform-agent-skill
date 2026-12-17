#!/usr/bin/env sh
# yt-longform universal installer (POSIX sh; macOS, Linux, Git Bash). Same behaviour as install-universal.ps1.
# Usage: sh installers/install-universal.sh [install|update|verify|uninstall|list] [agent ...] [--native] [--link] [--force]
# Agents: claude-code codex gemini-cli github-copilot opencode cursor   (none given = every detected agent)
set -eu
SKILL=yt-longform
SRC=$(cd "$(dirname "$0")/.." && pwd)
MODE=install; NATIVE=0; LINK=0; FORCE=0; AGENTS=""
for a in "$@"; do case "$a" in
  install|update|verify|uninstall|list) MODE=$a ;;
  --native) NATIVE=1 ;; --link) LINK=1 ;; --force) FORCE=1 ;;
  -*) echo "unknown flag $a" >&2; exit 2 ;; *) AGENTS="$AGENTS $a" ;; esac; done
command -v sha256sum >/dev/null 2>&1 && SHA="sha256sum" || SHA="shasum -a 256"
ALL="claude-code codex gemini-cli github-copilot opencode cursor"
has() { command -v "$1" >/dev/null 2>&1; }
detect() { case "$1" in
  claude-code) has claude || [ -d "$HOME/.claude" ] ;;
  codex) has codex || [ -d "$HOME/.codex" ] ;;
  gemini-cli) has gemini ;;
  github-copilot) has code || has code-insiders || [ -d "$HOME/.copilot" ] ;;
  opencode) has opencode || [ -d "$HOME/.config/opencode" ] ;;
  cursor) has cursor || [ -d "$HOME/.cursor" ] ;; esac; }
dest_of() { case "$1" in
  claude-code|cursor) echo "$HOME/.claude/skills" ;;
  codex) echo "$HOME/.agents/skills" ;;
  gemini-cli) [ $NATIVE = 1 ] && echo "$HOME/.gemini/skills" || echo "$HOME/.agents/skills" ;;
  github-copilot) echo "$HOME/.copilot/skills" ;;
  opencode) if [ $NATIVE = 0 ] && [ -e "$HOME/.claude/skills/$SKILL" ]; then echo "$HOME/.claude/skills"
            elif [ $NATIVE = 0 ] && [ -e "$HOME/.agents/skills/$SKILL" ]; then echo "$HOME/.agents/skills"
            else echo "$HOME/.config/opencode/skills"; fi ;; esac; }
check_tree() {  # $1 = dir, $2 = manifest file; prints problems
  ( cd "$1" && $SHA -c "$2" 2>/dev/null | grep -v ': OK$' ) || true; }
MAN="$SRC/SHA256_MANIFEST.txt"; [ -f "$MAN" ] || { echo "manifest missing in $SRC" >&2; exit 1; }
VER=$(cat "$SRC/VERSION")
if [ "$MODE" != list ] && [ -n "$(check_tree "$SRC" "$MAN")" ]; then echo "canonical package does not match its manifest; run scripts/make_manifest.py" >&2; exit 1; fi
if [ "$MODE" = list ]; then for a in $ALL; do d=no; detect $a && d=yes; printf '%-15s detected=%-4s dest=%s/%s\n' $a $d "$(dest_of $a)" $SKILL; done; exit 0; fi
[ -n "$AGENTS" ] || for a in $ALL; do detect $a && AGENTS="$AGENTS $a"; done
STAMP=$(date +%Y%m%d-%H%M%S); BK="$HOME/.yt-longform-backups/$STAMP"; DONE=""; RC=0
for a in $AGENTS; do
  dir=$(dest_of "$a") || { echo "unknown agent $a" >&2; exit 2; }
  [ -n "$dir" ] || { echo "unknown agent $a" >&2; exit 2; }
  case " $DONE " in *" $dir "*) echo "$a: shares $dir/$SKILL (already handled)"; continue ;; esac
  DONE="$DONE $dir"; dst="$dir/$SKILL"
  case "$MODE" in
  verify)
    if [ ! -e "$dst" ]; then echo "$a: NOT INSTALLED ($dst)"
    else p=$(check_tree "$dst" "$MAN"); if [ -z "$p" ]; then echo "$a: OK $dst"; else echo "$a: MISMATCH $dst"; echo "$p" | head -3; RC=1; fi; fi ;;
  uninstall)
    if [ ! -e "$dst" ]; then echo "$a: ABSENT"
    elif [ -L "$dst" ]; then rm "$dst"; echo "$a: REMOVED link $dst"
    else mkdir -p "$BK"; cp -R "$dst" "$BK/$(echo "$dir" | tr '/:' '__')"; rm -rf "$dst"; echo "$a: REMOVED $dst (backup in $BK)"; fi ;;
  *)
    if [ -L "$dst" ] && [ "$(cd "$dst" && pwd -P)" = "$(cd "$SRC" && pwd -P)" ]; then echo "$a: LINKED $dst -> canonical"; continue; fi
    if [ -e "$dst" ]; then
      if [ -z "$(check_tree "$dst" "$MAN")" ]; then echo "$a: UP TO DATE $dst"; continue; fi
      own=""; [ -f "$dst/SHA256_MANIFEST.txt" ] && own=$(check_tree "$dst" "$dst/SHA256_MANIFEST.txt") || own="no manifest"
      old=$(cat "$dst/VERSION" 2>/dev/null || echo 0.0.0)
      newer=$(printf '%s\n%s\n' "$old" "$VER" | sort -V | tail -1)
      if [ $FORCE = 0 ] && [ "$newer" = "$old" ] && [ "$old" != "$VER" ]; then echo "$a: SKIPPED installed $old is newer (use --force)"; continue; fi
      if [ $FORCE = 0 ] && [ -n "$own" ]; then echo "$a: SKIPPED locally modified copy at $dst (use --force)"; continue; fi
      mkdir -p "$BK"; cp -R "$dst" "$BK/$(echo "$dir" | tr '/:' '__')"; rm -rf "$dst"; echo "$a: previous $old backed up to $BK"
    fi
    mkdir -p "$dir"
    if [ $LINK = 1 ]; then ln -s "$SRC" "$dst"
    else mkdir -p "$dst"; ( cd "$SRC" && cut -c67- SHA256_MANIFEST.txt; echo SHA256_MANIFEST.txt ) | while IFS= read -r f; do
           mkdir -p "$dst/$(dirname "$f")"; cp "$SRC/$f" "$dst/$f"; done
         printf '{"skill":"%s","version":"%s","source":"%s","installed":"%s"}\n' $SKILL "$VER" "$SRC" "$STAMP" > "$dst/.yt-longform-install.json"; fi
    if [ -z "$(check_tree "$dst" "$MAN")" ]; then echo "$a: INSTALLED $dst (verified)"; else echo "$a: ERROR verifying $dst"; RC=1; fi ;;
  esac
done
exit $RC
