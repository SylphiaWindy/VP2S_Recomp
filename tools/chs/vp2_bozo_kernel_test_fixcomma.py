from pathlib import Path
p = Path(__file__).resolve().parents[2] / 'chs_src/tests/test_bozo_kernel.py'
src = p.read_text(encoding='utf-8')
n = src.count("splitlines(),[,\n")
src = src.replace("splitlines(),[,\n", "splitlines(),[\n")
p.write_text(src, encoding='utf-8')
print('fixed', n)