from pathlib import Path
import csv,json,hashlib,zipfile,shutil,subprocess,sys,io
from datetime import datetime
root=Path(__file__).parent.resolve();out=Path.home()/'Documents/MH370-analysis/Suomi-paper-figures';a=Path('/tmp/mh370-dec16-analysis');n=a/'npp-calibrated';e=Path.home()/'Downloads/mh370-exchange/core/run-j'
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
arch={}
for f in [*e.glob('run-j-repro-radar/run.json'),*e.glob('run-j-waypoints/run.json'),*[h/'run.json' for h in [a/'df-large-radar',a/'waypoints-large-radar',n/'df-tempered-h150420',n/'waypoints-tempered-h150420',n/'df-tempered-h150420-sat',n/'df-tempered-h150420-sat-omit',n/'waypoints-tempered-h150420-sat',n/'waypoints-tempered-sat-omit',root/'df-chi',root/'waypoints-chi']]]:
 j=json.loads(f.read_text());arch[f.parent.name]={'runtime_s':j['runtime_s'],'threads':j['threads'],'run_metadata_sha256':digest(f),'config_basenames':[Path(v).name for v in j['config_paths']]}
(root/'run-manifest.json').write_text(json.dumps(arch,indent=2))
(root/'source-notes.md').write_text("""# Suomi NPP conditional sensitivity for Flight MH370 Revisited

The Word companion contains figure-by-figure methods, captions, Table 1, runtime assumptions and numerical limitations. In filenames, df means Davey plus fuel without waypoint conditioning. Revised radar is present in the main paper set. The separate SATCOM-only treatment omits primary radar after the common initialisation at 18:01:49. True in the pixel column means the particle filter assimilated the quantity conditional on it being MH370; False omits it. All latitudes ending in S are positive degrees south. mode_lat, lat and all coordinates used in gridded inputs follow signed geodetic latitude.

## Source and implementation
- Ulich and Bodin candidate as reported by Victor Iannello (13 December 2026). https://mh370.radiantphysics.com/2026/12/13/was-mh370-detected-by-an-earth-observation-satellite/
- New radar evidence and registration, Victor Iannello (15 December 2026). https://mh370.radiantphysics.com/2026/12/15/mh370-new-evidence-validates-the-lido-hotel-radar-image/
- NASA LAADS DAAC. VIIRS Collection 2 Day/Night Band radiance and geolocation, granule A2014066.1854. https://doi.org/10.5067/VIIRS/VNP02DNB.002 and https://doi.org/10.5067/VIIRS/VNP03DNB.002
- NOAA/JPSS (2015). Platform Holly DNB calibration and validation, slides 7–8. https://www.star.nesdis.noaa.gov/jpss/documents/meetings/2015/SJASTM/Session6a-VIIRS.pdf
- Liao et al. (2013). On-orbit performance. https://doi.org/10.1002/2013JD020475
- The Journal of Navigation, Preparing your materials, combination line/tone artwork, 800 dpi greyscale TIFF. Word PNGs are rendered at 600 dpi and all plates have a final width of 127 mm. https://www.cambridge.org/core/journals/journal-of-navigation/information/author-instructions/preparing-your-materials
- Flight engine base 1244b7c6f0843b9f7f5a8621c577fd1ef4943c23. Propagation used all five autopilot modes, four seeds (11–14), 175,000 particles/seed for the Suomi treatments, and 3,000 end-of-flight handoff rows per seed and handoff epoch. Revised-radar controls used four seeds of 700,000. Endpoint row effective sample sizes assume independent rows and are upper bounds when ancestors are shared.
- Peak in Fig. 5 means the two-dimensional MAP per unit area under the timing-only flight-impact treatment. A latitude median, peak of the one-dimensional marginal, and coordinates of the two-dimensional peak can differ. Chart smoothing in arc-relative coordinates is 3 NM across and 12 NM along the arc on the planning grid. Historical artwork in Figures 2(a) and 7(a,b) is taken from the author's figure source. Main shape changes need the matched control. Regional plot limits are for display. The Figure 11/12 contours on unsearched ground are normalised over the displayed planning grid (84–108°E, 20–45°S); the probability-of-success calculations use the full posterior normalisation.
- Figures 8 and 9 are based on the flight-impact distribution. Figure 9 forecasts acoustic detectability; it assimilates no acoustic event. Panel a uses ten sites with usable arrival-window records; panel b follows the archived station comparison including the reference-only NEAMS curve. Suomi-acoustic-denominators.csv identifies the network, energy denominator and threshold. Figure 9a only overlays sampled site counts within the marked band. The recently recovered radio/radar evidence and hypothesised optical association are distinct.
- The aircraft-photo sensitivity uses the 25 NM width, 20-day reporting delay, joint photo and Réunion recovery surface within the expanded 35-find drift analysis. It is independent of the Pléiades/COSMO-SkyMed identification in Figure 7b. The 50 NM probability integrates weighted surface-impact rows about Lyne's nominated coordinates. Lyne_percentile is the accumulated mass with map density at least as large as the site's; values greater than 99 put the point outside the 99% HPD region for that specified model and smoothing. These included files use the paper's arc-coordinate map estimator. Earlier Lyne comparisons used isotropic geographic smoothing and may differ near a contour boundary.
- Table 1 weights the four final-frequency treatments by their probability of historical non-detection from equal treatment priors. Predicted block success uses the full post-search probability on eligible ground times 0.94. Suomi-search-block-cross-validation.csv retrains each ranking on three seeds and scores on the held-out seed. Other leave-one-out ranges for blocks use the same pooled polygons and should be interpreted separately. Rank 1 for the Holland model has poor held-out support.
- The separate analysis-data archive verifies numerical results offline with NumPy. Its table columns D7/D8/D9/D10 in the compact particle files are logarithmic flight weights. drift is a log likelihood from the two-ocean arithmetic mixture. miss and unsearched are different geographic coverage factors. The archived engine, forcing and hydrophone model dependencies are needed to regenerate the simulations from scratch. The figure sources retain project-specific filesystem locations.
""")
with zipfile.ZipFile(out/'Suomi-analysis-data.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for f in root.glob('*-audit.npz'):z.write(f,'inputs/'+f.name)
 for f in out.glob('Suomi-*.csv'):z.write(f,'tables/'+f.name)
 for f in ['verify_tables.py','common.py','spatial.py','planning.py','cv.py','hydro.py','artwork.py','paper_panels.py','robustness.py','run_ocean.py','ocean_prep.py','sat_summary.py','sat_pair.py','chi_runs.py','assess_pairs.py']:z.write(root/f,'analysis/'+f)
 for f in [n/'fit.py',n/'h150420.toml',n/'pixel-geometry.json',n/'height-geometry.json',a/'radar-new.toml',a/'radar-registration.txt',root/'release.toml',root/'run-manifest.json',root/'chi.log',root/'spatial.log',root/'run-ocean.log',root/'hydro.log']:z.write(f,'provenance/'+f.name)
 for f in [root/'blocks.npz',root/'acoustic-chart.npz',root/'df-tempered-h150420-spatial.npz',root/'geo.npz']:z.write(f,'fields/'+f.name)
 for folder in [root/'fit-engine/crates',root/'fit-engine/hypotheses/suomi-light']:
  for f in sorted(folder.rglob('*')):
   if f.is_file() and f.suffix in ['.rs','.toml']:z.write(f,'instrumented-engine/'+str(f.relative_to(root/'fit-engine')))
 for f in [root/'fit-engine/Cargo.toml',root/'fit-engine/Cargo.lock']:z.write(f,'instrumented-engine/'+f.name)
 z.write(root/'source-notes.md','README.md')
with zipfile.ZipFile(out/'Suomi-JON-paper-figures.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for ext,sub in [('png','Word-PNG'),('tif','Journal-TIFF'),('csv','Tables')]:
  for f in sorted(out.glob('*.'+ext)):z.write(f,sub+'/'+f.name)
 z.write(out/'Suomi-paper-results.docx','Suomi-paper-results.docx')
 z.write(root/'source-notes.md','README.md');z.write(root/'run-manifest.json','run-manifest.json')
for name in ['Suomi-JON-paper-figures.zip','Suomi-analysis-data.zip']:
 with zipfile.ZipFile(out/name) as z:assert z.testzip() is None
work=root/'verify-bundle'
with zipfile.ZipFile(out/'Suomi-analysis-data.zip') as z:
 for nm in z.namelist():
  if nm.startswith(('inputs/','tables/')) or nm=='analysis/verify_tables.py':z.extract(nm,work)
subprocess.run([sys.executable,str(work/'analysis/verify_tables.py')],check=True)
print('Both archives passed CRC checks.')
