import importlib.util, sys
def load(path='operators/v1/core.py', name='v1core_mod'):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); sys.modules[name]=m; spec.loader.exec_module(m); return m
