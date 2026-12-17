// Calls the archived SATCOM model without running the flight filter.
use std::path::Path;
use satcom::{load_epochs,bfo_without_bias_hz as bfo};
fn main(){
    let args:Vec<_>=std::env::args().collect();
    let epochs=load_epochs(Path::new(&args[1]),Path::new(&args[2])).unwrap();
    for mut e in epochs {
        if e.id!="m0019a" && e.id!="m0019b" {continue}
        let delta=|vu| bfo(&e,-37.2,89.64043621961909,35000.,-450.,0.,vu)+150.;
        println!("{},{:.10},{:.10},{:.10}",e.id,delta(0.),delta(-1000.)-delta(0.),delta(1000.)-delta(0.));
        if e.id=="m0019a" {
            e.satellite_km=geo::Vec3::new(18122.9,38080.0,828.5);
            e.satellite_velocity_km_s=geo::Vec3::new(0.00216,-0.00107,0.06390);
            e.satellite_afc_hz=29.;
            println!("KLIA,{:.10}",bfo(&e,2.75,101.71,0.,0.,0.,0.)+150.);
            e.satellite_km=geo::lla_to_ecef(0.,64.5,36210.12);
            e.satellite_velocity_km_s=geo::Vec3::new(0.,0.,0.);
            e.satellite_afc_hz=0.;
            println!("ideal,{:.10}",bfo(&e,7.,95.,0.,0.,450.,0.));
        }
    }
}
