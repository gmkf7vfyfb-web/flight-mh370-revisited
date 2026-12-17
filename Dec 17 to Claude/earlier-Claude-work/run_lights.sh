#!/bin/bash
# Light-as-evidence inspection runs: waypoint-family Run J chain (tag run-j, 1244b7c) at reduced size, plus a position fix per light.
LT=$HOME/mh370/light-test; E=$LT/engine; cd "$E" || exit 2
S=config/sensitivity; X=$S/fuel-fixes; F=$S/early-families; RJ=$S/run-j
COMMON="config/davey2016-inmarsat.toml $S/no-exhaustion-prior.toml $X/s1-factor.toml $X/s2-temperature.toml $X/s3-internal.toml $X/s4-ceiling.toml $X/s5-hard-reject.toml $X/s6-tanks.toml $S/reference-snapshots.toml $F/radar-full.toml"
CX="$X/s7-single-engine.toml $X/s8-hold-taper.toml $X/inop-flow-fix.toml"
CHAIN="$COMMON $CX $F/speed-envelope-throughout.toml $S/handoff-lookahead-d.toml $RJ/obs-bfo432.toml $RJ/kx.toml $F/route-sampler.toml $RJ/size-sampler.toml"
BIN_NEW=$E/target/release/mh370; BIN_OLD=$HOME/mh370/bin-1244b7c
mkdir -p "$LT/out"; rm -f "$LT/DONE" "$LT/FAILED"
runone() {
  tag=$1; bin=$2; light=$3
  echo "$(date -u +%FT%TZ) START $tag" >> "$LT/timeline.txt"
  if [ -n "$light" ]; then LC="$LT/cfg/$light-light.toml"; else LC=""; fi
  RAYON_NUM_THREADS=24 "$bin" $CHAIN $LC "$LT/cfg/$tag-size.toml" "$LT/out/$tag" > "$LT/out/$tag.log" 2>&1
  echo "$(date -u +%FT%TZ) END $tag exit $?" >> "$LT/timeline.txt"
}
runone control-orig "$BIN_OLD" ""
runone control "$BIN_NEW" ""
runone L1_e0 "$BIN_NEW" L1_e0
runone L1_e50 "$BIN_NEW" L1_e50
runone L2_e0 "$BIN_NEW" L2_e0
runone L2_e50 "$BIN_NEW" L2_e50
cat /sys/fs/cgroup/memory.events >> "$LT/timeline.txt"
touch "$LT/DONE"
