# nontarget.py : answer regions on the recent exams of the 19 women WITHOUT target regions, under the decision rules of the report
# (cache; tv8.answers = pairs + stability by score; time13.answers = + constellation rule) -> stdout (work/nontarget.txt).
import io, contextlib, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import tv8, time13
W = [f'w{i:02d}' for i in range(1, 39)]
NEG = [w for w in W if all(np.load(f'data/{w}/{v}_recent_target.npz')['region_mask'].max() == 0 for v in ('CC', 'MLO'))]
print('women without target regions:', len(NEG))
for name, A in (('pairs, no time rule', tv8.answers(20, None)), ('pairs + stable by score', tv8.answers(20, 15)),
                ('pairs + stable by score + constellation (delivered)', time13.answers(1.0, time13.temporal.Z_INC))):
    c = {w: sum(len(A[(w, v+'_recent')]) for v in ('CC', 'MLO')) for w in NEG}
    print(f'{name}: regions {sum(c.values())} on {sum(x > 0 for x in c.values())} women', {w: x for w, x in c.items() if x})
