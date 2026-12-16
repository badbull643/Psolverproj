#!/usr/bin/env bash
# Only the hardcoded EXPOSED development fixture is supported by this script.
set -euo pipefail
umask 077
root="$(git rev-parse --show-toplevel)"
research="$root/v211_discovery"
evidence="$(realpath -m "$1")"
stage="$(mktemp -d "${RUNNER_TEMP:-/tmp}/v211-stage.XXXXXXXX")"
cid=''
cleanup() {
  if [[ -n "$cid" ]]; then docker rm -f "$cid" >/dev/null 2>&1 || true; fi
  rm -rf -- "$stage"
}
trap cleanup EXIT
mkdir -p "$evidence"/{probe,cold,sliced}
mkdir -p "$stage"/{source,probe-input,worker-input}
python3 "$research/audit/static_audit.py" > "$evidence/actual-allowlist.json"
cmp "$evidence/actual-allowlist.json" "$research/audit/ALLOWLIST.json"
cp -R "$research/strict_source/psolve" "$stage/source/"
cp "$research/isolation/probe.py" "$stage/probe-input/"
cp "$research/isolation/engineering-input.json" "$stage/worker-input/input.json"
cp "$research/dev/config.json" "$stage/worker-input/config.json"
printf 'external reference canary, not mounted\n' > "$stage/host-only-canary"
# No nested mount, symlink, device or other foreign data in the curated inputs.
if find "$stage/source" "$stage/probe-input" "$stage/worker-input" ! -type f ! -type d -print -quit | grep -q .; then exit 1; fi
(cd "$stage"; find source probe-input worker-input -type f -print0 | sort -z | xargs -0 sha256sum) > "$evidence/mounted-inputs.sha256"
git rev-parse HEAD > "$evidence/repository-commit.txt"
uname -a > "$evidence/host-kernel.txt"
docker version > "$evidence/docker-version.txt"
# The engineering run records the resolved image digest. Any future primary
# protocol must predeclare and pin the digest from a separately reviewed image.
image_tag='python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016'
docker pull "$image_tag" | tee "$evidence/image-pull.txt"
docker image inspect "$image_tag" > "$evidence/image.json"
image="$(docker image inspect "$image_tag" --format '{{index .RepoDigests 0}}')"
[[ "$image" == *@sha256:* ]]
printf '%s\n' "$image" > "$evidence/image-digest.txt"
uidgid="$(id -u):$(id -g)"
[[ "${uidgid%%:*}" != 0 ]]
run() {
  local name="$1" input="$2" output="$3"; shift 3
  cid="$(docker create --network none --read-only --cap-drop ALL --security-opt no-new-privileges=true \
    --ipc none --pids-limit 64 --memory 1024m --memory-swap 1024m --cpus 1 \
    --user "$uidgid" --hostname psolver-v211 --workdir /source \
    --mount "type=bind,src=$stage/source,dst=/source,readonly,bind-propagation=rprivate,bind-recursive=readonly" \
    --mount "type=bind,src=$input,dst=/input,readonly,bind-propagation=rprivate,bind-recursive=readonly" \
    --mount "type=bind,src=$output,dst=/out,bind-propagation=rprivate,bind-recursive=disabled" \
    --entrypoint /usr/bin/env "$image" -i PATH=/usr/local/bin:/usr/bin:/bin LANG=C.UTF-8 \
    PYTHONPATH=/source PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python -B "$@")"
  docker inspect "$cid" > "$evidence/$name-container-before.json"
  python3 "$research/isolation/inspect_container.py" "$evidence/$name-container-before.json" "$stage/source" "$input" "$output" "$uidgid" "$image"
  set +e
  timeout --signal=TERM --kill-after=10s 100s docker start -a "$cid" 2>&1 | tee "$evidence/$name-stdout.txt"
  local code="${PIPESTATUS[0]}"
  set -e
  docker inspect "$cid" > "$evidence/$name-container-after.json"
  docker rm -f "$cid" >/dev/null; cid=''
  [[ "$code" == 0 ]]
  python3 - "$evidence/$name-container-after.json" <<'PY'
import json,sys
s=json.load(open(sys.argv[1]))[0]['State']
assert s['ExitCode']==0 and not s['OOMKilled'] and not s['Running'],s
PY
}
run probe "$stage/probe-input" "$evidence/probe" /input/probe.py "$stage/host-only-canary" "$root/.git/config"
[[ -s "$evidence/probe/probe.json" ]]
worker_args=(-m psolve.worker --input /input/input.json --config /input/config.json --directory /out)
run cold "$stage/worker-input" "$evidence/cold" "${worker_args[@]}"
run pause "$stage/worker-input" "$evidence/sliced" "${worker_args[@]}" --slice-expansions 1
cp "$evidence/sliced/result.json" "$evidence/paused-result.json"
cp "$evidence/sliced/checkpoint.json" "$evidence/paused-checkpoint.json"
cp "$evidence/sliced/events.jsonl" "$evidence/paused-events.jsonl"
run resume "$stage/worker-input" "$evidence/sliced" "${worker_args[@]}" --resume
python3 "$research/isolation/verify_engineering.py" "$evidence"
(cd "$stage"; sha256sum -c "$evidence/mounted-inputs.sha256") > "$evidence/post-run-input-check.txt"
(cd "$evidence"; find . -type f ! -name evidence.sha256 -print0 | sort -z | xargs -0 sha256sum) > "$evidence/evidence.sha256"
echo 'Exposed engineering isolation and restart checks complete. Zero primary trials.'
