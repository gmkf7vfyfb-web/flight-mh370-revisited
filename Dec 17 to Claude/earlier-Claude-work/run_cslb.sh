#!/bin/bash
# Seeds 3-6 for the control and the published-candidate runs (sigma 1 NM and 3 NM, certain), same size as seeds 1-2.
LT=$HOME/mh370/light-test; E=$LT/engine; cd "$E" || exit 2
S=config/sensitivity; X=$S/fuel-fixes; F=$S/early-families; RJ=$S/run-j
COMMON="config/davey2016-inmarsat.toml $S/no-exhaustion-prior.toml $X/s1-factor.toml $X/s2-temperature.toml $X/s3-internal.toml $X/s4-ceiling.toml $X/s5-hard-reject.toml $X/s6-tanks.toml $S/reference-snapshots.toml $F/radar-full.toml"
CX="$X/s7-single-engine.toml $X/s8-hold-taper.toml $X/inop-flow-fix.toml"
CHAIN="$COMMON $CX $F/speed-envelope-throughout.toml $S/handoff-lookahead-d.toml $RJ/obs-bfo432.toml $RJ/kx.toml $F/route-sampler.toml $RJ/size-sampler.toml"
BIN=$E/target/release/mh370
rm -f "$LT/CSLB_DONE"
runone() {
  tag=$1; light=$2
  echo "$(date -u +%FT%TZ) START $tag" >> "$LT/timeline-cslb.txt"
  if [ -n "$light" ]; then LC="$LT/cfg/$light-light.toml"; else LC=""; fi
  RAYON_NUM_THREADS=20 "$BIN" $CHAIN $LC "$LT/cfg/$tag-size.toml" "$LT/out/$tag" > "$LT/out/$tag.log" 2>&1
  echo "$(date -u +%FT%TZ) END $tag exit $?" >> "$LT/timeline-cslb.txt"
}
runone control-b "" &
runone CSL_e0_s1-b CSL_e0_s1 &
runone CSL_e0_s3-b CSL_e0_s3 &
wait
cat /sys/fs/cgroup/memory.events >> "$LT/timeline-cslb.txt"
touch "$LT/CSLB_DONE"
