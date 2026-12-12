"""Plot the rounded interval data. Run after proper_band.py."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

data = np.loadtxt('proper-band.csv', delimiter=',', skiprows=1)
assert data.shape == (65, 5) and np.array_equal(data[:, 0], np.arange(65))
x = data[:, 0]/64-1
ink, muted = '#10273e', '#4d6276'
fig = plt.figure(figsize=(10, 6), facecolor='white')
ax = fig.add_axes([.11, .21, .75, .56])
fig.text(.055, .905, 'Later exits move the response zero to lower wavenumbers',
         fontsize=17, weight='bold', color=ink)
fig.text(.055, .845, 'Freely falling observers synchronized at entry  ·  Positive shear, 1% entry fraction',
         color=muted, fontsize=12)
ax.set(xlim=(-1.025, .025), ylim=(.34, .50), yticks=np.arange(.35, .51, .025))
ax.set_ylabel('Entry wavenumber ratio  r', color=ink, labelpad=12)
ax.set_xlabel('Exit field offset  ×  1,000', color=ink, labelpad=8)
ax.tick_params(colors=muted, length=0, pad=7)
for spine in ax.spines.values():
    spine.set_visible(False)
ax.grid(axis='y', color='#e7edf3', lw=.75)
for col, name, color, marker in [(1, 'Mixed', '#006e74', 'o'), (3, 'Cubic', '#9d4330', 's')]:
    lo, hi = data[:, col:col+2].T/1e6
    assert np.all(lo < hi)
    # Monotonicity encloses the full graph between adjacent certified nodes.
    ax.fill_between(np.repeat(x, 2)[1:-1], np.repeat(lo[1:], 2), np.repeat(hi[:-1], 2),
                    color=color, alpha=.18, linewidth=0)
    mid = (lo+hi)/2
    ax.plot(x, mid, color=color, lw=2, marker=marker, markevery=8, ms=5)
    ax.text(.04, mid[-1], name+'\n'+f'{mid[-1]:.4f}', color=color, va='center',
            fontsize=11, weight='bold', clip_on=False)
fig.text(.055, .045, 'Shading bounds the root between adjacent samples. Lines join interval midpoints. Zero offset is the reference exit.',
         fontsize=9.5, color=muted)
fig.savefig('proper-band.png', dpi=160)
