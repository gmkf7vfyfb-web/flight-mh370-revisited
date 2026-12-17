//! A direct airborne point source on the Ulich and Bodin sight line. The reference
//! position is the investigators' FL380 location. Heights change that position
//! along the measured line of sight. A Gaussian timing error is integrated
//! under locally constant horizontal ground velocity. Density is per km².
use hypothesis::{EpochView, Hypothesis, StateView};
use serde::Deserialize;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Light {
    unix_s: f64, latitude_deg: f64, longitude_deg: f64, reference_ft: f64,
    azimuth_deg: f64, zenith_deg: f64, sigma_km: f64, sigma_seconds: f64,
    uniform_height_ft: Option<[f64;2]>,
}
pub fn new(v: &toml::Value) -> Result<Box<dyn Hypothesis>, String> {
    let light: Light = v.clone().try_into().map_err(|e| format!("suomi-light: {e}"))?;
    if !(light.sigma_km > 0.0 && light.sigma_seconds >= 0.0 && light.zenith_deg.abs() < 90.0) {
        return Err("invalid Suomi scale or angle".into());
    }
    if light.uniform_height_ft.is_some_and(|[lo,hi]| !(lo.is_finite() && hi.is_finite() && hi>lo && light.zenith_deg > 0.0)) { return Err("invalid uniform height interval".into()); }
    Ok(Box::new(light))
}
fn point_log_density(e: f64, n: f64, time_e: f64, time_n: f64, s: f64) -> f64 {
    let var = s*s;
    let det = var*(var + time_e*time_e + time_n*time_n);
    let quad = (var*(e*e+n*n) + (e*time_n - n*time_e).powi(2)) / det;
    -(2.0*std::f64::consts::PI).ln() - 0.5*(det.ln()+quad)
}

#[link(name="m")]
extern "C" { fn erfc(x: f64) -> f64; }

/// log(P[Z>x]); the normal tail expansion avoids underflow for distant particles.
fn log_sf(x: f64) -> f64 {
    if x < 26.0 {
        return (0.5 * unsafe { erfc(x / 2.0_f64.sqrt()) }).ln();
    }
    let r=1.0/(x*x);
    -0.5*x*x - x.ln() - 0.5*(2.0*std::f64::consts::PI).ln() + (-r + 3.0*r*r - 15.0*r.powi(3) + 105.0*r.powi(4)).ln_1p()
}
/// Log probability between two standard-normal quantiles; use the nearer tail.
fn normal_interval(lo: f64, hi: f64) -> f64 {
    let (a,b) = if lo > 0.0 {(log_sf(lo),log_sf(hi))} else {(log_sf(-hi),log_sf(-lo))};
    a + (-(b-a).exp_m1()).ln()
}
fn uniform_ray_log_density(along: f64, cross: f64, ut: f64, uc: f64,
                           sigma: f64, a: f64, b: f64) -> f64 {
    let cross_var=sigma*sigma+uc*uc;
    let mean=ut*uc/cross_var*cross;
    let conditional_sd=sigma*(1.0+ut*ut/cross_var).sqrt();
    let p=normal_interval((along-mean-b)/conditional_sd,(along-mean-a)/conditional_sd);
    -0.5*((2.0*std::f64::consts::PI*cross_var).ln()+cross*cross/cross_var)+p-(b-a).ln()
}

impl Hypothesis for Light {
    fn observations(&self) -> Vec<String> {vec!["viirs:csl".into()]}
    fn extra_epochs(&self) -> Vec<(String, f64)> {vec![("csl".into(), self.unix_s)]}
    fn epoch_log_likelihood(&self, ep: &EpochView, p: &StateView) -> f64 {
        if ep.id != "csl" {return 0.0}
        let phi = self.latitude_deg.to_radians();
        let eccentricity2 = 0.0066943799901413165;
        let scale = (1.0-eccentricity2*phi.sin().powi(2)).sqrt();
        let east_km = (p.longitude_deg-self.longitude_deg).to_radians()*6378.137/scale*phi.cos();
        let north_km = (p.latitude_deg-self.latitude_deg).to_radians()*6378.137*(1.0-eccentricity2)/scale.powi(3);
        let shift = (p.altitude_ft-self.reference_ft)*0.0003048*self.zenith_deg.to_radians().tan();
        let (east,north)=self.azimuth_deg.to_radians().sin_cos();
        let kts_to_km = 1.852*self.sigma_seconds/3600.0;
        if let Some([lo,hi])=self.uniform_height_ft {
            let scale=0.0003048*self.zenith_deg.to_radians().tan();
            let ve=p.ground_velocity_east_kt*kts_to_km;
            let vn=p.ground_velocity_north_kt*kts_to_km;
            return uniform_ray_log_density(east_km*east+north_km*north,east_km*north-north_km*east,
                   ve*east+vn*north,ve*north-vn*east,self.sigma_km,
                   (lo-self.reference_ft)*scale,(hi-self.reference_ft)*scale);
        }
        point_log_density(east_km-shift*east,north_km-shift*north,
                          p.ground_velocity_east_kt*kts_to_km,p.ground_velocity_north_kt*kts_to_km,self.sigma_km)
    }
}
#[cfg(test)]
mod tests {
    use super::{point_log_density,uniform_ray_log_density};
    #[test]
    fn ray_matches_direct_quadrature() {
        for (along,cross) in [(0.1,0.3),(-5.5,-0.45),(3.0,0.55),(4.75,-2.6),(24.0,1.0)] {
            let (a,b)=(-5.358,0.932);
            let got=uniform_ray_log_density(along,cross,0.05,-0.07,0.4,a,b);
            let mut pieces=Vec::new();
            for i in 0..12000 {
                let h=a+(b-a)*(i as f64+0.5)/12000.0;
                pieces.push(point_log_density(along-h,cross,0.05,-0.07,0.4));
            }
            let top=pieces.iter().copied().fold(f64::NEG_INFINITY,f64::max);
            let expected=top+(pieces.iter().map(|v|(v-top).exp()).sum::<f64>()/12000.0).ln();
            assert!((got-expected).abs()<0.0004,"{}: {} vs {}",along,got,expected);
        }
    }
    #[test]
    fn aligned_velocity_broadens_only_its_own_axis() {
        let expected = -(2.0*std::f64::consts::PI*2.0*5.0).ln()-0.5*(1.0+4.0);
        let got = point_log_density(5.0,4.0,21.0_f64.sqrt(),0.0,2.0);
        assert!((got-expected).abs()<1e-12);
    }
}
