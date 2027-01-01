#!/usr/bin/env bash
# Build the character and make it do every move: ./build.sh [--draft] [--only MOVE,MOVE]
# The steps are in cat shelf, in character-kit/build.sh. This gets the newest cat shelf into build/ first, or takes the
# copy that CAT_SHELF names: CAT_SHELF=~/cat-shelf ./build.sh
set -eu
cd "$(dirname "${BASH_SOURCE[0]}")"
if [[ -z ${CAT_SHELF:-} ]]; then
    CAT_SHELF=build/cat-shelf
    if [[ -d $CAT_SHELF ]]; then
        git -C "$CAT_SHELF" pull -q --ff-only || echo "Note: no newer cat shelf could be fetched, so the last one is used." >&2
    else
        git clone -q --depth 1 https://github.com/danvollans/cat-shelf "$CAT_SHELF"
    fi
fi
exec "$CAT_SHELF/character-kit/build.sh" "$@"
