export PATH=/Users/pete/.rustup/toolchains/1.98.0-aarch64-apple-darwin/bin:$PATH
export CARGO_HOME=/tmp/mh370-dec16-analysis/cargo-home
cd /tmp/suomi-figures-dec16
(cd fit-engine && cargo build --release --offline -p mh370 -j 5 > ../fit-build.log 2>&1) &
pa=$!
(cd ocean-engine && cargo test --release --offline -p mh370-hypotheses --lib --no-run -j 4 > ../ocean-build.log 2>&1) &
pb=$!
wait $pa && wait $pb
