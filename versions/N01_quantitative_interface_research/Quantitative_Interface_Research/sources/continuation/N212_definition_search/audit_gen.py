"""Append `#print axioms` for every theorem of a Paper file (used by build.sh)."""
import re, sys
s = open(sys.argv[1], encoding='utf-8').read().rstrip(); ns = sys.argv[3]
names = re.findall(r'^theorem (\S+)', s, re.M); assert s.endswith('end ' + ns)
s = s[:-len('end ' + ns)] + '\n' + '\n'.join('#print axioms %s.%s' % (ns, n) for n in names) + '\nend %s\n' % ns
open(sys.argv[2], 'w', encoding='utf-8').write(s)
