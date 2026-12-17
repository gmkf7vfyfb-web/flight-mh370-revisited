"""Version of the 35-item side-by-side map figure (drift35-maps-side-by-side) with, in panel (a), the timing-only 99.9999 % region
(dotted, as in fig-lyne-end-point-with-tail-contours) and Lyne's source point (filled circle).
The saved figure is the base layer (pixel-registered: panel (a) frame 11.0 mm from the left, 9.0 mm from the bottom, 50.0 mm wide, 63.41 mm high,
longitude 86-102 E, Mercator latitude 41-24 S); the new line, marker and one key row are drawn on top. A vector PDF is made by merging the overlay onto the original PDF page.
Run in the workspace with orig_word.png, orig.pdf, jon_helper.py, arcgeo.py and the hand-off eof-final-handoff-df.npz (artifact 4d45eed1)."""
import numpy as np, os, sys, io
sys.path.insert(0, os.getcwd())
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy.ndimage import gaussian_filter
from PIL import Image
from pypdf import PdfReader, PdfWriter, PageObject, Transformation
import jon_helper as J
J.jon_style()
OUT = 'figs'; os.makedirs(OUT, exist_ok=True); NAME = 'fig-impact-map-with-99-9999-region-and-lyne-source-point'
merc = lambda la: np.degrees(np.arcsinh(np.tan(np.radians(la))))
# --- timing-only (D7) hand-off, 0.1 deg histogram, 0.3 deg smoothing (as make_fig_contours.py)
H = np.load(host.artifact_path('4d45eed1-578b-46d8-90d9-0d5d87fbbd04'), allow_pickle=False)
la = H['latitude_deg'].astype(float); lo = H['longitude_deg'].astype(float); lw = H['log_weight_D7']
w = np.exp(lw-np.nanmax(lw[np.isfinite(lw)])); w[~np.isfinite(w)] = 0; w /= w.sum()
lat_e = np.arange(-46, -18, 0.1); lon_e = np.arange(80, 112, 0.1); latc = 0.5*(lat_e[1:]+lat_e[:-1]); lonc = 0.5*(lon_e[1:]+lon_e[:-1])
h, _, _ = np.histogram2d(la, lo, bins=[lat_e, lon_e], weights=w); h7s = gaussian_filter(h, 3.0)
s_ = np.sort(h7s.ravel())[::-1]; c_ = np.cumsum(s_)/s_.sum(); THR = s_[np.searchsorted(c_, 0.999999)]
HOLE = (-33.0, 100.28)
# --- geometry of the saved figure (600 dpi, 3000 px = 127 mm); panel (a) frame in pixels from the top-left
DPI = 600; PXW = 3000; EXTRA = 84; base = Image.open('orig_word.png').convert('RGB'); arr = np.asarray(base); PXH = arr.shape[0]+EXTRA
mm = lambda v: v/25.4*DPI
yl = (-41.0, -24.0); xl = (86.0, 102.0); aw = 50.0; ahc = aw*(merc(yl[1])-merc(yl[0]))/(xl[1]-xl[0]); Hmm = 9.0+ahc+5.0
L = mm(11.0); R = mm(11.0+aw); Tpx = mm(Hmm)-mm(9.0+ahc); Bpx = mm(Hmm)-mm(9.0)   # from the top of the original figure
def build(with_bg):
    fig = plt.figure(figsize=(PXW/DPI, PXH/DPI), dpi=DPI)
    if with_bg: fig.figimage(arr, 0, EXTRA, origin='upper', zorder=-10)
    ax = fig.add_axes([L/PXW, 1-Bpx/PXH, (R-L)/PXW, (Bpx-Tpx)/PXH]); ax.patch.set_alpha(0); ax.set_xlim(xl); ax.set_ylim(merc(yl[0]), merc(yl[1])); ax.axis('off')
    ax.contour(lonc, merc(latc), h7s, levels=[THR], colors='k', linewidths=1.2, linestyles=[':'], zorder=8)
    ax.plot([HOLE[1]], [merc(HOLE[0])], 'o', mfc='k', mec='k', ms=3.5, ls='none', zorder=10)
    hh = [Line2D([], [], color='k', lw=1.2, ls=':', label='99.9999 % region before the added evidence'),
          Line2D([], [], ls='none', marker='o', mfc='k', mec='k', ms=3.5, label="Lyne's source point")]
    fig.legend(handles=hh, loc='lower center', bbox_to_anchor=(0.5, mm(0.3)/PXH), ncol=2, frameon=False, fontsize=6.3, handlelength=2.4, columnspacing=3.0, borderaxespad=0, borderpad=0)
    return fig
if __name__ == '__main__':
    fig = build(True)
    CAP = open('caption_new.txt').read(); NOTE = open('note_new.txt').read()
    fs = J.save_jon(fig, NAME, CAP, NOTE, outdir=OUT); plt.close(fig)
    # vector PDF: original page moved up by the extra height, overlay merged on top
    ov = build(False); buf = io.BytesIO(); ov.savefig(buf, format='pdf', facecolor='none', transparent=True); plt.close(ov); buf.seek(0)
    o = PdfReader('orig.pdf').pages[0]; ow, oh = float(o.mediabox.width), float(o.mediabox.height); ovp = PdfReader(buf).pages[0]
    newh = float(ovp.mediabox.height); dy = newh-oh
    page = PageObject.create_blank_page(width=ow, height=newh); page.merge_transformed_page(o, Transformation().translate(0, dy)); page.merge_page(ovp)
    wr = PdfWriter(); wr.add_page(page); wr.write(f'{OUT}/{NAME}.pdf')
    print(fs, 'orig pdf pts', ow, oh, 'new', ow, newh, 'dy', dy, 'canvas px', PXW, PXH)
    print('greyscale check', [J.greyscale_check(f) for f in fs if f.endswith('.png')])
