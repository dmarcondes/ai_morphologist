"""layout_tools (r3): query the REPAIRED session layouts (physical mine sites).

Copied from work/r2/layout/layout_tools.py (same API, same conventions); changes in r3:
  * default data file is work/r3/layout/layouts.pkl, written by work/r3/layout/repair.py;
  * use_layout(path) switches the data file (e.g. the r2 pickle, to switch the repair off);
  * site_kind(sid) in {'boxed', 'probable_unboxed'};
  * classify_points(...) returns an extra array 'kind' ('' if no site within tolerance);
  * box_flags(fid): one string per box: '' (box on a site), 'displaced' (box that founded a removed site; it is
    returned by box_sites with the id of the true site it is a displaced copy of), 'slip' (box on no object;
    box_sites returns -1), 'unregistered' (frame not registered; box_sites returns -1);
  * box_sites_r2(fid): the r2 assignment (ids of removed sites included), for reference;
  * removed_sites(): dict of the sites removed by the repair (their r2 records + the test values).

ANALYSIS INSTRUMENT ONLY. The layouts are built from the targets (frame_target.npz); never use them in an operator.

Conventions (unchanged from r2)
-------------------------------
* Coordinates are image pixels (y, x), frame 512 x 640, same as the boxes [y0, x0, y1, x1].
* Site ids: sid = 100*(session+1) + P's site index (morning 1xx, noon 2xx, afternoon 3xx); ids of r2 are kept;
  sites removed by the repair no longer exist; the probable never-boxed morning places are 190 and 191.
  site_label(sid) gives 'session:index' ('morning:90', 'morning:91' for the probable ones). -1 = no site.
* Box size = sqrt(height*width). frame_at_size = the layout's map->frame scale (px per map unit = predicted AT box
  size of the frame). A site is "in view" when its predicted centre lies in [-0.5+margin, W-0.5-margin] x
  [-0.5+margin, H-0.5-margin]. Expected box size = site median (box size / frame AT size) x frame AT size
  (NaN for probable sites: they have no box).
"""
import os
import pickle
import numpy as np

PKL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'layouts.pkl')
PKL_R2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'r2', 'layout', 'layouts.pkl')
_L = None
_PATH = PKL


def use_layout(path):
    """Switch the data file (PKL = repaired r3, PKL_R2 = r2 without repair). Returns the loaded dict."""
    global _L, _PATH
    _PATH = os.path.abspath(path); _L = None
    return load()


def load(path=None):
    """Load (once) and return the layout dict: keys frames, sites, nn_spacing, H, W, sessions, note
    (+ removed, box_repairs, probable, rule in the repaired pickle)."""
    global _L
    if path is not None and os.path.abspath(path) != _PATH:
        return use_layout(path)
    if _L is None:
        with open(_PATH, 'rb') as fh:
            _L = pickle.load(fh)
    return _L


def _f(fid):
    return load()['frames'][fid]


def site_label(sid):
    """int site id -> 'session:index' (or '' for -1)."""
    if sid < 0:
        return ''
    return load()['sites'][int(sid)]['label']


def site_info(sid):
    """dict of a site: sess, index, label, kind, map_xy (AT units), cls (majority box class; 'unknown' for probable
    sites), cls_counts, cls_consistency, n_boxed (frames where boxed), boxed_frames, rel_size (median box size /
    frame AT size), n_view (registered frames with predicted centre in frame), n_view_halfAT (>= 0.5 AT inside)."""
    return load()['sites'][int(sid)]


def site_kind(sid):
    """'boxed' (site founded by boxes) or 'probable_unboxed' (never boxed, added by the r3 repair)."""
    return load()['sites'][int(sid)].get('kind', 'boxed')


def session_sites(sess, kinds=None):
    """sorted list of site ids of a session (optionally only those whose kind is in `kinds`)."""
    return sorted(q for q, v in load()['sites'].items() if v['sess'] == sess and
                  (kinds is None or v.get('kind', 'boxed') in kinds))


def removed_sites():
    """{sid: record} of the sites removed by the repair ({} for the r2 pickle)."""
    return load().get('removed', {})


def registered(fid):
    """True if the frame is registered to its session layout."""
    return bool(_f(fid)['registered'])


def box_sites(fid):
    """int array, one site id per box (frame_target order); -1 if the frame is not registered or the box is a slip
    (see box_flags)."""
    return _f(fid)['box_sites'].copy()


def box_flags(fid):
    """str array, one per box: '' | 'displaced' | 'slip' | 'unregistered' (see module doc)."""
    f = _f(fid)
    if 'box_flag' in f:
        return f['box_flag'].copy()
    fl = np.array(['' if q >= 0 else 'unregistered' for q in f['box_sites']], dtype='<U12')
    return fl if f['registered'] else np.array(['unregistered'] * len(f['box_sites']), dtype='<U12')


def box_sites_r2(fid):
    """r2 assignment of the boxes (before the repair)."""
    f = _f(fid)
    return f.get('box_sites_r2', f['box_sites']).copy()


def frame_at_size(fid):
    """Frame's AT box size in px as predicted by the layout (fallback for unregistered frames)."""
    f = _f(fid)
    return float(f['scale']) if f['registered'] else float(f['medAT_boxes'])


def project(fid, sids=None):
    """predicted (y, x) px of sites (default: all of the session) in frame fid -> (sids, array (n,2))."""
    L = load(); f = _f(fid)
    if not f['registered']:
        return np.zeros(0, int), np.zeros((0, 2))
    if sids is None:
        sids = session_sites(f['sess'])
    sids = np.asarray(sids, int)
    a, c = f['G']
    z = np.array([complex(*L['sites'][q]['map_xy']) for q in sids])
    p = (z - c) / a
    return sids, np.stack([p.imag, p.real], 1) if len(p) else np.zeros((0, 2))


def to_map(fid, yx):
    """frame px (y, x) points -> session map coordinates (x, y) in AT units (array (n,2)); NaN if not registered."""
    f = _f(fid); yx = np.asarray(yx, float).reshape(-1, 2)
    if not f['registered']:
        return np.full((len(yx), 2), np.nan)
    a, c = f['G']
    z = a * (yx[:, 1] + 1j * yx[:, 0]) + c
    return np.stack([z.real, z.imag], 1)


def from_map(fid, xy):
    """session map (x, y) AT units -> frame px (y, x); NaN if not registered."""
    f = _f(fid); xy = np.asarray(xy, float).reshape(-1, 2)
    if not f['registered']:
        return np.full((len(xy), 2), np.nan)
    a, c = f['G']
    p = (xy[:, 0] + 1j * xy[:, 1] - c) / a
    return np.stack([p.imag, p.real], 1)


def _inside(yx, margin, L):
    y, x = yx[:, 0], yx[:, 1]
    return (x >= -0.5 + margin) & (x <= L['W'] - 0.5 - margin) & (y >= -0.5 + margin) & (y <= L['H'] - 0.5 - margin)


def sites_in_view(fid, margin=0, kinds=None):
    """List of dicts, one per session site (optionally of the given kinds) whose predicted centre is in the frame at
    least `margin` px inside. Keys: site, label, kind, y, x, cls, boxed, n_boxed, n_view, n_view_halfAT, exp_size,
    at_size. [] if the frame is not registered."""
    L = load(); f = _f(fid)
    if not f['registered']:
        return []
    sids, P = project(fid, session_sites(f['sess'], kinds))
    ok = _inside(P, margin, L)
    boxed = set(f['box_sites'][f['box_sites'] >= 0].tolist())
    A = frame_at_size(fid)
    out = []
    for q, (y, x) in zip(sids[ok], P[ok]):
        s = L['sites'][int(q)]
        out.append(dict(site=int(q), label=s['label'], kind=s.get('kind', 'boxed'), y=float(y), x=float(x),
                        cls=s['cls'], boxed=int(q) in boxed, n_boxed=s['n_boxed'], n_view=s['n_view'],
                        n_view_halfAT=s['n_view_halfAT'], exp_size=s['rel_size'] * A, at_size=A))
    return out


def classify_points(fid, yx, tol_at=0.5):
    """For points (y, x) of frame fid: nearest projected site (all kinds) within tol_at * frame_at_size(fid).
    Returns dict of arrays: site (id or -1), boxed (that site has a box in this frame), dist_at (distance to the
    nearest site in frame AT sizes; NaN if unregistered), nearest (nearest site id regardless of tolerance),
    kind (site_kind of `site`, '' if -1)."""
    L = load(); f = _f(fid)
    yx = np.asarray(yx, float).reshape(-1, 2)
    n = len(yx)
    res = dict(site=-np.ones(n, int), boxed=np.zeros(n, bool), dist_at=np.full(n, np.nan), nearest=-np.ones(n, int),
               kind=np.array([''] * n, dtype='<U16'))
    if not f['registered'] or n == 0:
        return res
    sids, P = project(fid)
    A = frame_at_size(fid)
    D = np.hypot(yx[:, None, 0] - P[None, :, 0], yx[:, None, 1] - P[None, :, 1]) / A
    j = np.argmin(D, 1)
    d = D[np.arange(n), j]
    boxed = set(f['box_sites'][f['box_sites'] >= 0].tolist())
    res['nearest'] = sids[j]; res['dist_at'] = d
    hit = d <= tol_at
    res['site'] = np.where(hit, sids[j], -1)
    res['boxed'] = np.array([h and int(q) in boxed for h, q in zip(hit, sids[j])], bool)
    res['kind'] = np.array([site_kind(q) if q >= 0 else '' for q in res['site']], dtype='<U16')
    return res


def frames_of_session(sess, registered_only=False):
    L = load()
    return [k for k in sorted(L['frames']) if L['frames'][k]['sess'] == sess and
            (not registered_only or L['frames'][k]['registered'])]
