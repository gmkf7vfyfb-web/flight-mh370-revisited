use rand::{SeedableRng, Rng};
use rand_chacha::ChaCha8Rng;
fn main() {
    for seed in 1..=24 {
        let mut rng = ChaCha8Rng::seed_from_u64(seed);
        for stream in [u64::MAX, 3000u64<<32, ((1<<16)|3000u64)<<32, ((2<<16)|3000u64)<<32, ((3<<16)|3000u64)<<32, ((4<<16)|3000u64)<<32] {
            rng = ChaCha8Rng::seed_from_u64(seed);
            rng.set_stream(stream);
            print!("{:.17} ",rng.gen::<f64>());
        }
        println!();
    }
}
