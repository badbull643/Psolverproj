#!/usr/bin/env bash
# External host launcher. No mathematical algorithm or reference file.
set -euo pipefail
umask 077
phase="$1"; mode="$2"; case_id="$3"; evidence="$(realpath -m "$4")"
[[ "$phase" == start || "$phase" == finish ]]
[[ "$mode" == engineering || "$mode" == primary ]]
[[ "$case_id" =~ ^(E00|P0[1-5])$ ]]
root="$(git rev-parse --show-toplevel)"; research="$root/v211_full_structure"; isolation="$root/v211_discovery/isolation"
stage="${RUNNER_TEMP:?}/v211-f3-stage-$case_id"
image='python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016'
uidgid="$(id -u):$(id -g)"; [[ "${uidgid%%:*}" != 0 ]]
cid=''
trap 'if [[ -n "$cid" ]]; then docker rm -f "$cid" >/dev/null 2>&1 || true; fi' EXIT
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
  docker inspect "$cid" > "$evidence/$name-before.json"
  python3 "$isolation/inspect_container.py" "$evidence/$name-before.json" "$stage/source" "$input" "$output" "$uidgid" "$image"
  set +e
  timeout --signal=TERM --kill-after=10s 260s docker start -a "$cid" 2>&1 | tee "$evidence/$name-stdout.txt"
  local code="${PIPESTATUS[0]}"
  set -e
  docker inspect "$cid" > "$evidence/$name-after.json"
  docker rm -f "$cid" >/dev/null; cid=''
  [[ "$code" == 0 ]]
  python3 - "$evidence/$name-after.json" <<'PY'
import json,sys
s=json.load(open(sys.argv[1]))[0]['State']
assert s['ExitCode']==0 and not s['OOMKilled'] and not s['Running'],s
PY
}
worker=(-m psolve.worker --input /input/input.json --config /input/config.json --directory /out)
if [[ "$phase" == start ]]; then
  [[ ! -e "$stage" && ! -e "$evidence" ]]
  mkdir -p "$stage"/{source,probe-input,worker-input} "$evidence"/{probe,worker,sealed-first}
  python3 "$research/audit/static_audit.py" > "$evidence/actual-allowlist.json"
  cmp "$evidence/actual-allowlist.json" "$research/audit/ALLOWLIST.json"
  git rev-parse HEAD > "$evidence/repository-commit.txt"
  printf '%s\n' "$mode" > "$evidence/mode.txt"
  printf '%s\n' "$case_id" > "$evidence/case.txt"
  cp -R "$research/strict_source/psolve" "$stage/source/"
  cp "$isolation/probe.py" "$stage/probe-input/"
  if [[ "$mode" == primary ]]; then
    input="$(python3 "$research/runner/check_cohort.py" "$root" "$case_id")"
  else
    [[ "$case_id" == E00 ]]
    input="$research/dev/engineering-input.json"
  fi
  cp "$input" "$stage/worker-input/input.json"
  cp "$research/dev/config.json" "$stage/worker-input/config.json"
  cp "$stage/worker-input/"{input,config}.json "$evidence/"
  printf 'unmounted host-only canary\n' > "$stage/host-only-canary"
  if find "$stage/source" "$stage/probe-input" "$stage/worker-input" ! -type f ! -type d -print -quit | grep -q .; then exit 1; fi
  (cd "$stage"; find source probe-input worker-input -type f -print0 | sort -z | xargs -0 sha256sum) > "$evidence/mounted-inputs.sha256"
  uname -a > "$evidence/kernel.txt"
  docker version > "$evidence/docker-version.txt"
  docker pull "$image" | tee "$evidence/image-pull.txt"
  docker image inspect "$image" > "$evidence/image.json"
  run probe "$stage/probe-input" "$evidence/probe" /input/probe.py "$stage/host-only-canary" "$root/.git/config"
  python3 - "$evidence/probe/probe.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1])); assert len(d)==15 and all(d.values())
PY
  run first "$stage/worker-input" "$evidence/worker" "${worker[@]}" --slice-expansions 128
  cp -R "$evidence/worker/." "$evidence/sealed-first/"
  (cd "$evidence"; find sealed-first -type f -print0 | sort -z | xargs -0 sha256sum) > "$evidence/first-seal.sha256"
  [[ -s "$evidence/sealed-first/result.json" ]]
  # Workflow uploads the first-seal artifact before invoking finish.
else
  [[ "$(cat "$evidence/mode.txt")" == "$mode" && "$(cat "$evidence/case.txt")" == "$case_id" ]]
  [[ "$(cat "$evidence/repository-commit.txt")" == "$(git rev-parse HEAD)" ]]
  (cd "$evidence"; sha256sum -c first-seal.sha256)
  (cd "$stage"; sha256sum -c "$evidence/mounted-inputs.sha256")
  diff -r "$evidence/sealed-first" "$evidence/worker"
  status="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["status"])' "$evidence/sealed-first/result.json")"
  if [[ "$status" == paused ]]; then
    run resume "$stage/worker-input" "$evidence/worker" "${worker[@]}" --resume
  fi
  (cd "$stage"; sha256sum -c "$evidence/mounted-inputs.sha256") > "$evidence/post-run-input-check.txt"
  (cd "$evidence"; find . -type f ! -name evidence.sha256 -print0 | sort -z | xargs -0 sha256sum) > "$evidence/evidence.sha256"
fi
