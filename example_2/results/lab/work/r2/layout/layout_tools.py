"""layout_tools: query the session layouts (physical mine sites) built from the boxes by referee P.

ANALYSIS INSTRUMENT ONLY. The layouts are built from the targets (frame_target.npz); never use them in an operator.

Data: one file, work/r2/layout/layouts.pkl (made by build_layouts.py from out/maps.pkl). numpy only.

Conventions
-----------
* Coordinates are image pixels (y, x), frame 512 x 640, same as the boxes [y0, x0, y1, x1].
* Site ids are ints, unique across sessions: sid = 100*(session+1) + P's site index,
  i.e. morning = 100..1xx, noon = 200..2xx, afternoon = 300..3xx.  'morning:16' == 116.
  Use site_label(sid) to get the 'session:index' string.  -1 = no site.
* Box size = sqrt(height*width) with height = y1-y0, width = x1-x0 (as in P1_map_lib).
* frame AT size (frame_at_size) = the layout's map->frame scale (px per map unit); the map unit is defined as the
  median projected AT box size over the whole session, so this is the AT box size the layout predicts for the frame.
  It exists for every registered frame, with or without AT boxes. For unregistered frames it falls back to the
  frame's median AT box size, or median box size / 0.45 if the frame has only AP boxes (NaN if no boxes).
* A site is "in view" when its predicted centre lies in [-0.5+margin, W-0.5-margin] x [-0.5+margin, H-0.5-margin]
  (pixel-edge convention of P1_map_s3_value.inside; pixel centres are integers).
* Expected box size of a site in a frame = (median over the site's boxes of box size / frame_at_size of that box's
  frame) * frame_at_size(this frame).

Example
-------
    import sys; sys.path.insert(0, '/lab/work/r2/layout')
    import layout_tools as lt
    lt.registered('f0016'); lt.box_sites('f0016'); lt.sites_in_view('f0016', margin=10)
    lt.classify_points('f0006', [(55, 49)])
"""
import os
import pickle
import numpy as np

PKL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'layouts.pkl')
_L = None


def load(path=PKL):
    """Load (once) and return the layout dict: keys frames, sites, nn_spacing, H, W, sessions, note."""
    global _L
    if _L is None or path != PKL:
        with open(path, 'rb') as fh:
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
    """dict of a site: sess, index, label, map_xy (AT units), cls (majority box class), cls_counts,
    cls_consistency, n_boxed (frames where boxed), boxed_frames, rel_size (median box size / frame AT size),
    n_view (registered frames with predicted centre in frame), n_view_halfAT (>= 0.5 frame AT size inside)."""
    return load()['sites'][int(sid)]


def session_sites(sess):
    """sorted list of site ids of a session."""
    return sorted(q for q, v in load()['sites'].items() if v['sess'] == sess)


def registered(fid):
    """True if the frame is registered to its session layout."""
    return bool(_f(fid)['registered'])


def box_sites(fid):
    """int array, one site id per box of the frame (same order as frame_target boxes); -1 if the frame is not
    registered or the box matched no site."""
    return _f(fid)['box_sites'].copy()


def frame_at_size(fid):
    """Frame's AT box size in px as predicted by the layout (see module doc; fallback for unregistered frames)."""
    f = _f(fid)
    return float(f['scale']) if f['registered'] else float(f['medAT_boxes'])


def project(fid, sids=None):
    """predicted (y, x) px of sites (default: all of the session) in frame fid -> (sids, array (n,2)).
    Empty if not registered."""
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


def sites_in_view(fid, margin=0):
    """List of dicts, one per session site whose predicted centre is in the frame at least `margin` px inside.
    Keys: site, label, y, x, cls, boxed (bool, has a box in this frame), n_boxed (frames of the session where it
    is boxed), n_view (registered frames with its centre in view), n_view_halfAT, exp_size (expected box size px,
    see module doc), at_size (frame_at_size). [] if the frame is not registered."""
    L = load(); f = _f(fid)
    if not f['registered']:
        return []
    sids, P = project(fid)
    ok = _inside(P, margin, L)
    boxed = set(f['box_sites'][f['box_sites'] >= 0].tolist())
    A = frame_at_size(fid)
    out = []
    for q, (y, x) in zip(sids[ok], P[ok]):
        s = L['sites'][int(q)]
        out.append(dict(site=int(q), label=s['label'], y=float(y), x=float(x), cls=s['cls'], boxed=int(q) in boxed,
                        n_boxed=s['n_boxed'], n_view=s['n_view'], n_view_halfAT=s['n_view_halfAT'],
                        exp_size=s['rel_size'] * A, at_size=A))
    return out


def classify_points(fid, yx, tol_at=0.5):
    """For points (y, x) of frame fid: nearest projected site within tol_at * frame_at_size(fid).
    Returns dict of arrays: site (id or -1), boxed (bool: that site has a box in this frame), dist_at (distance to
    the nearest site of the session in frame AT sizes, whatever the tolerance; NaN if unregistered), nearest
    (id of nearest site regardless of tolerance, -1 if unregistered).
    The nearest site is searched among all sites of the session; a site within tolerance of an in-frame point is
    necessarily in view or at most tol_at AT outside the frame border (box centres of border-cut mines can be)."""
    L = load(); f = _f(fid)
    yx = np.asarray(yx, float).reshape(-1, 2)
    n = len(yx)
    res = dict(site=-np.ones(n, int), boxed=np.zeros(n, bool), dist_at=np.full(n, np.nan), nearest=-np.ones(n, int))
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
    return res


def frames_of_session(sess, registered_only=False):
    L = load()
    return [k for k in sorted(L['frames']) if L['frames'][k]['sess'] == sess and
            (not registered_only or L['frames'][k]['registered'])]
