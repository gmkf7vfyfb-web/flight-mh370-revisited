"""Compare connected trial and production HPD regions on the same geographical grid."""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy.ndimage import label

from plot_maps import assets, root


def components(mass, cell_area, credible_level):
    density = mass / cell_area
    order = np.argsort(density.ravel())[::-1]
    total = np.cumsum(mass.ravel()[order])
    cutoff = density.ravel()[order[np.searchsorted(total, credible_level * total[-1])]]
    labels, count = label(density >= cutoff, structure=np.ones((3, 3), bool))
    probabilities = np.bincount(labels.ravel(), weights=mass.ravel(), minlength=count + 1)
    large = np.flatnonzero(probabilities[1:] >= .001) + 1
    return labels, large, probabilities


def compare(results, grid, trial_path, output):
    with np.load(trial_path) as trial, np.load(results / 'impact-maps.npz') as full:
        assert np.array_equal(grid['x'], full['x']) and np.array_equal(grid['y'], full['y'])
        area = grid['cell'].astype(float)
        rows = []
        overlaps = []
        for treatment in ['D7','D8','D9','D10']:
            for stage, trial_stage in [('flight','flight'),('drift','drift'),('post_search','post')]:
                old = trial[treatment + trial_stage].astype(float)
                new = full[treatment + '_' + stage].astype(float)
                assert old.shape == new.shape == area.shape
                old /= old.sum()
                new /= new.sum()
                trial_labels, trial_ids, trial_probs = components(old, area, .9)
                full_labels, full_ids, full_probs = components(new, area, .9)
                trial_set, full_set = trial_labels > 0, full_labels > 0
                merged = trial_set | full_set
                common = trial_set & full_set
                rows.append(dict(D=treatment, stage=stage, credible_level=.9,
                    trial_islands=len(trial_ids), production_islands=len(full_ids),
                    trial_90_area_km2=float(area[trial_set].sum()),
                    production_90_area_km2=float(area[full_set].sum()),
                    footprint_area_jaccard=float(area[common].sum()/area[merged].sum()),
                    production_mass_in_trial_90_pct=100*new[trial_set].sum(),
                    trial_mass_in_production_90_pct=100*old[full_set].sum(),
                    whole_density_overlap_pct=100*np.minimum(old,new).sum()))
                trial_ranks = trial_ids[np.argsort(trial_probs[trial_ids])[::-1]]
                full_ranks = full_ids[np.argsort(full_probs[full_ids])[::-1]]
                for rank, component in enumerate(trial_ranks, 1):
                    region = trial_labels == component
                    cross = np.bincount(full_labels[region], weights=area[region], minlength=len(full_probs))
                    best = full_ranks[np.argmax(cross[full_ranks])] if len(full_ranks) else 0
                    has_match = bool(best and cross[best] > 0)
                    overlaps.append(dict(D=treatment, stage=stage, trial_island_rank=rank,
                        trial_mass_pct=100*trial_probs[component], full_mass_in_trial_island_pct=100*new[region].sum(),
                        best_overlapping_production_rank=int(np.flatnonzero(full_ranks==best)[0]+1) if has_match else 0,
                        trial_area_overlapped_by_best_pct=100*cross[best]/area[region].sum() if has_match else 0.))
    pd.DataFrame(rows).to_csv(output/'trial-and-production-islands.csv',index=False)
    pd.DataFrame(overlaps).to_csv(output/'matched-trial-islands.csv',index=False)


def main():
    with np.load(root/'diagnostic-inputs/geo.npz') as grid:
        compare(root/'paper/results',grid,assets/'df-tempered-h150420-spatial.npz',root/'paper/results')


if __name__ == '__main__':
    main()
