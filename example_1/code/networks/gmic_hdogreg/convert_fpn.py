import torch, pickle, sys, types, collections
import segmentation_models_pytorch as smp
missing = set()
class AnyModule(torch.nn.Module):
    pass
class U(pickle.Unpickler):
    def find_class(self, mod, name):
        try:
            return super().find_class(mod, name)
        except Exception:
            missing.add(f"{mod}.{name}")
            return type(name, (AnyModule,), {})
pm = types.SimpleNamespace(Unpickler=U, load=lambda f, **kw: U(f, **kw).load(), __name__="pickle")
old = torch.load("HDoGReg/models/trainedFPN.pth", map_location="cpu", weights_only=False, pickle_module=pm)
sd = old.state_dict(); print("missing classes:", sorted(missing)[:12], "...", len(missing)); print("old keys:", len(sd))
act = sys.argv[1] if len(sys.argv) > 1 else None
new = smp.FPN(encoder_name="inceptionv4", encoder_weights=None, classes=1, activation=act, in_channels=1)
nk = new.state_dict()
miss = [k for k in nk if k not in sd]; extra = [k for k in sd if k not in nk]
print("new keys:", len(nk), "| missing in old:", len(miss), miss[:5], "| unused old:", len(extra), extra[:5])
shape_bad = [k for k in nk if k in sd and nk[k].shape != sd[k].shape]; print("shape mismatches:", shape_bad[:5])
if not miss and not shape_bad:
    new.load_state_dict({k: sd[k] for k in nk}); torch.save(new.state_dict(), "HDoGReg/models/trainedFPN_state_dict.pt"); print("saved state dict")
print("old head modules:", [n for n, _ in old.named_children()], "| segmentation_head:", getattr(old, "segmentation_head", None) and [type(m).__name__ for m in old.segmentation_head])
