# ast_compare.py : compare operators/final/*.py with work/r2/op_F/*.py ignoring docstrings and comments (AST dump).
# Run: PYTHONDONTWRITEBYTECODE=1 python -I reviews/M2/ast_compare.py
import ast, glob, os, difflib
L = '/lab/'
def strip(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and node.body and \
           isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], 'value', None), ast.Constant) and \
           isinstance(node.body[0].value.value, str):
            node.body = node.body[1:] or [ast.Pass()]
    return tree
for f in sorted(glob.glob(L+'operators/final/*.py')):
    b = os.path.basename(f); g = L+'work/r2/op_F/'+b
    A = ast.unparse(strip(ast.parse(open(g).read()))).splitlines()
    B = ast.unparse(strip(ast.parse(open(f).read()))).splitlines()
    d = [l for l in difflib.unified_diff(A, B, 'op_F/'+b, 'final/'+b, lineterm='', n=0)]
    print('==', b, 'code identical' if not d else 'CODE DIFFERS:')
    for l in d[:40]: print('   ', l)
