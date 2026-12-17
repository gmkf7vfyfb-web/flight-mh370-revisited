//! Radar fixes: primary-radar positions at fixed times, each scored as an isotropic Gaussian in
//! great-circle distance (NM), optionally mixed with a broad outlier component so a misread or
//! spurious plot cannot dominate. Used for the military returns after the continuous track ends
//! at 18:01:49: the sparse plots in the 18:03-18:15 gap and the last return at 18:22:12, which
//! Davey (2016, p. 21) used only qualitatively. Densities are normalised (per NM^2), so the
//! module adds the same constant to every trajectory family's evidence.

use hypothesis::{EpochView, Hypothesis, StateView};
use serde::Deserialize;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Fix {
    epoch: String,
    unix_s: f64,
    latitude_deg: f64,
    longitude_deg: f64,
    sd_nm: f64,
    /// Optional per-fix override of the hypothesis-level outlier fraction (probability that this
    /// plot is unrelated to the aircraft). Absent = use the hypothesis-level value, so existing
    /// configurations are unchanged.
    #[serde(default)]
    outlier_fraction: Option<f64>,
    /// Optional per-fix override of the outlier standard deviation (NM).
    #[serde(default)]
    outlier_sd_nm: Option<f64>,
}

/// A plot whose time is known but whose along-track position is not usable: scored only by its
/// cross-track distance from the great circle `from` -> `to` (a 1-D Gaussian, per NM). Used for
/// the dense VAMPI-MEKAR band, whose plots lie on the airway but whose labels are unreadable.
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Track {
    epoch: String,
    unix_s: f64,
    from: (f64, f64),
    to: (f64, f64),
    sd_nm: f64,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Params {
    #[serde(default)]
    fixes: Vec<Fix>,
    #[serde(default)]
    tracks: Vec<Track>,
    /// Prior probability that a plot is unrelated to the aircraft's position (0 = none).
    #[serde(default)]
    outlier_fraction: f64,
    /// Standard deviation of the outlier component (NM).
    #[serde(default = "default_outlier_sd")]
    outlier_sd_nm: f64,
}

fn default_outlier_sd() -> f64 {
    50.0
}

struct RadarFix {
    params: Params,
}

pub fn new(params: &toml::Value) -> Result<Box<dyn Hypothesis>, String> {
    let params: Params = params.clone().try_into().map_err(|e| format!("radar-fix: {e}"))?;
    let ok = params.fixes.iter().all(|f| f.sd_nm > 0.0 && f.unix_s.is_finite())
        && params.tracks.iter().all(|t| t.sd_nm > 0.0 && t.unix_s.is_finite());
    let fix_outliers_ok = params.fixes.iter().all(|f| {
        f.outlier_fraction.map_or(true, |e| (0.0..1.0).contains(&e)) && f.outlier_sd_nm.map_or(true, |s| s > 0.0)
    });
    if !fix_outliers_ok {
        return Err("radar-fix: per-fix outlier_fraction must be in [0, 1) and outlier_sd_nm positive".into());
    }
    if (params.fixes.is_empty() && params.tracks.is_empty()) || !ok {
        return Err("radar-fix: need at least one fix or track, each with positive sd_nm and finite unix_s".into());
    }
    if !(0.0..1.0).contains(&params.outlier_fraction) || !(params.outlier_sd_nm > 0.0) {
        return Err("radar-fix: outlier_fraction must be in [0, 1) and outlier_sd_nm positive".into());
    }
    Ok(Box::new(RadarFix { params }))
}

/// Great-circle distance on a sphere of 3440.065 NM (haversine).
fn distance_nm(lat1: f64, lon1: f64, lat2: f64, lon2: f64) -> f64 {
    let (p1, p2) = (lat1.to_radians(), lat2.to_radians());
    let (dp, dl) = (p2 - p1, (lon2 - lon1).to_radians());
    let a = (dp / 2.0).sin().powi(2) + p1.cos() * p2.cos() * (dl / 2.0).sin().powi(2);
    2.0 * 3440.065 * a.sqrt().min(1.0).asin()
}

/// Signed cross-track distance (NM) of `p` from the great circle through `a` and `b`.
fn cross_track_nm(p: (f64, f64), a: (f64, f64), b: (f64, f64)) -> f64 {
    let v = |(lat, lon): (f64, f64)| {
        let (la, lo) = (lat.to_radians(), lon.to_radians());
        [la.cos() * lo.cos(), la.cos() * lo.sin(), la.sin()]
    };
    let (pa, pb, pp) = (v(a), v(b), v(p));
    let n = [pa[1] * pb[2] - pa[2] * pb[1], pa[2] * pb[0] - pa[0] * pb[2], pa[0] * pb[1] - pa[1] * pb[0]];
    let norm = (n[0] * n[0] + n[1] * n[1] + n[2] * n[2]).sqrt();
    let s = (n[0] * pp[0] + n[1] * pp[1] + n[2] * pp[2]) / norm;
    3440.065 * s.clamp(-1.0, 1.0).asin()
}

fn log_gauss1(d: f64, sd: f64) -> f64 {
    -0.5 * (d / sd).powi(2) - (sd * (2.0 * std::f64::consts::PI).sqrt()).ln()
}

fn log_gauss2(d: f64, sd: f64) -> f64 {
    -0.5 * (d / sd).powi(2) - (2.0 * std::f64::consts::PI * sd * sd).ln()
}

/// Log density of a plot at distance `d` from the aircraft: Gaussian, or a mixture with a broad
/// outlier component when `eps` > 0.
fn score(d: f64, sd: f64, eps: f64, outlier_sd: f64) -> f64 {
    let inlier = log_gauss2(d, sd);
    if eps == 0.0 {
        return inlier;
    }
    let (a, b) = ((1.0 - eps).ln() + inlier, eps.ln() + log_gauss2(d, outlier_sd));
    let m = a.max(b);
    m + ((a - m).exp() + (b - m).exp()).ln()
}

impl Hypothesis for RadarFix {
    fn observations(&self) -> Vec<String> {
        let fixes = self.params.fixes.iter().map(|f| &f.epoch);
        fixes.chain(self.params.tracks.iter().map(|t| &t.epoch)).map(|e| format!("radar:{e}")).collect()
    }

    fn extra_epochs(&self) -> Vec<(String, f64)> {
        let fixes = self.params.fixes.iter().map(|f| (f.epoch.clone(), f.unix_s));
        fixes.chain(self.params.tracks.iter().map(|t| (t.epoch.clone(), t.unix_s))).collect()
    }

    fn epoch_log_likelihood(&self, epoch: &EpochView, state: &StateView) -> f64 {
        if epoch.satcom {
            return 0.0;
        }
        if let Some(t) = self.params.tracks.iter().find(|t| t.epoch == epoch.id) {
            let d = cross_track_nm((state.latitude_deg, state.longitude_deg), t.from, t.to);
            return log_gauss1(d, t.sd_nm);
        }
        let Some(f) = self.params.fixes.iter().find(|f| f.epoch == epoch.id) else { return 0.0 };
        let d = distance_nm(state.latitude_deg, state.longitude_deg, f.latitude_deg, f.longitude_deg);
        let eps = f.outlier_fraction.unwrap_or(self.params.outlier_fraction);
        let outlier_sd = f.outlier_sd_nm.unwrap_or(self.params.outlier_sd_nm);
        score(d, f.sd_nm, eps, outlier_sd)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn ten_nm_past_mekar_is_ten_nm_from_mekar() {
        let d = distance_nm(6.5038889, 96.4911111, 6.5779, 96.3410);
        assert!((d - 10.0).abs() < 0.05, "{d}");
    }

    #[test]
    fn cross_track_of_ten_nm_past_mekar_on_n571_is_zero_and_vampi_is_on_its_line() {
        let (vampi, mekar, nilam) = ((6.1822222, 97.5855556), (6.5038889, 96.4911111), (6.7563889, 95.9766667));
        assert!(cross_track_nm((6.5779, 96.3410), mekar, nilam).abs() < 0.05);
        assert!(cross_track_nm(vampi, vampi, mekar).abs() < 1e-9);
        // Points either side of the line score by magnitude only; signs are opposite.
        let (n, s) = (cross_track_nm((6.45, 97.0), vampi, mekar), cross_track_nm((6.25, 97.0), vampi, mekar));
        assert!(n * s < 0.0);
    }

    #[test]
    fn an_outlier_mixture_is_bounded_below_by_its_broad_component() {
        let far = score(120.0, 3.0, 0.1, 50.0);
        assert!(far >= (0.1f64).ln() + log_gauss2(120.0, 50.0) - 1e-12);
        assert!((score(0.0, 3.0, 0.0, 50.0) - log_gauss2(0.0, 3.0)).abs() < 1e-15);
    }
}
