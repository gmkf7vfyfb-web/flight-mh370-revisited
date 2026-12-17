#!/bin/bash
# CSL as evidence: waypoint-family Run J chain (tag run-j, 1244b7c) at reduced size with the published Suomi NPP candidate as a position fix. Three runs in parallel.
LT=$HOME/mh370/light-test; E=$LT/engine; cd "$E" || exit 2
S=config/sensitivity; X=$S/fuel-fixes; F=$S/early-families; RJ=$S/run-j
COMMON="config/davey2016-inmarsat.toml $S/no-exhaustion-prior.toml $X/s1-factor.toml $X/s2-temperature.toml $X/s3-internal.toml $X/s4-ceiling.toml $X/s5-hard-reject.toml $X/s6-tanks.toml $S/reference-snapshots.toml $F/radar-full.toml"
CX="$X/s7-single-engine.toml $X/s8-hold-taper.toml $X/inop-flow-fix.toml"
CHAIN="$COMMON $CX $F/speed-envelope-throughout.toml $S/handoff-lookahead-d.toml $RJ/obs-bfo432.toml $RJ/kx.toml $F/route-sampler.toml $RJ/size-sampler.toml"
BIN=$E/target/release/mh370
mkdir -p "$LT/out"; rm -f "$LT/CSL_DONE"
runone() {
  tag=$1
  echo "$(date -u +%FT%TZ) START $tag" >> "$LT/timeline-csl.txt"
  RAYON_NUM_THREADS=16 "$BIN" $CHAIN "$LT/cfg/$tag-light.toml" "$LT/cfg/$tag-size.toml" "$LT/out/$tag" > "$LT/out/$tag.log" 2>&1
  echo "$(date -u +%FT%TZ) END $tag exit $?" >> "$LT/timeline-csl.txt"
}
runone CSL_e0_s1 &
runone CSL_e50_s1 &
runone CSL_e0_s3 &
wait
cat /sys/fs/cgroup/memory.events >> "$LT/timeline-csl.txt"
touch "$LT/CSL_DONE"
