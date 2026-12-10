"""Print JUnit totals per module and every skipped test with its reason.

Ant 1.8.2's JUnit4 adapter does not report @Ignore'd tests in its XML or console
output, so the skip report is read from the test sources: every @Ignore on a test
method or class of the modules that ran, with the reason upstream wrote next to it.
Exits non-zero when any test failed or errored, or when no test ran.
Usage: python3 test-report.py <results-dir> <repo-root> <module>...
"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

results, root, modules = sys.argv[1], sys.argv[2], sys.argv[3:]

print("==================== SKIPPED TESTS (@Ignore in source, not executed) ====================")
ann = re.compile(r'@Ignore(?:\("([^"]*)"\))?[^/]*(?://\s*(.*))?$')
decl = re.compile(r'(?:public\s+)?(?:final\s+)?(?:class\s+(\w+)|void\s+(\w+)\s*\()')
n = 0
for m in modules:
    tdir = os.path.join(root, f"org.springframework.{m}", "src", "test", "java")
    for path in sorted(glob.glob(os.path.join(tdir, "**", "*.java"), recursive=True)):
        lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
        cls = os.path.splitext(os.path.basename(path))[0]
        for i, line in enumerate(lines):
            s = line.strip()
            if s.startswith("//") or s.startswith("import"):
                continue
            if "@Ignore" not in s.split("//")[0]:
                continue
            mo = ann.search(s)
            if not mo:
                continue
            reason = (mo.group(1) or mo.group(2) or "").strip()
            target = None
            for j in range(i, min(i + 6, len(lines))):
                d = decl.search(lines[j].split("//")[0] if j > i else lines[j].split("@Ignore", 1)[1])
                if d:
                    target = f"{cls} (whole class)" if d.group(1) else f"{cls}.{d.group(2)}"
                    break
            if not reason:
                reason = "disabled upstream with a bare @Ignore (no reason given in the 3.0.7.RELEASE source)"
            n += 1
            print(f"SKIPPED org.springframework.{m}: {target or cls}: {reason}")
print(f"TOTAL SKIPPED (@Ignore): {n}")
print("Not run by design: classes matching **/Abstract*.class (spring-build test-run exclude) and "
      "classes not named *Test/*Tests (e.g. *TestsIgnore), exactly as upstream's batchtest selects them.")

grand = [0, 0, 0]
failed = []
print("==================== JUNIT TEST SUMMARY ====================")
for m in modules:
    t = f = e = 0
    for x in glob.glob(os.path.join(results, m, "TEST-*.xml")):
        s = ET.parse(x).getroot()
        t += int(s.get("tests", 0))
        f += int(s.get("failures", 0))
        e += int(s.get("errors", 0))
        for tc in s.findall("testcase"):
            for kind in ("failure", "error"):
                el = tc.find(kind)
                if el is not None:
                    failed.append(f"{m}: {tc.get('classname')}.{tc.get('name')} {kind.upper()}: "
                                  f"{(el.get('message') or '')[:200]}")
    grand = [grand[0] + t, grand[1] + f, grand[2] + e]
    print(f"org.springframework.{m}: tests run={t} passed={t - f - e} failures={f} errors={e}")
for line in failed:
    print(f"FAILED {line}")
print(f"TOTAL: tests run={grand[0]} passed={grand[0] - grand[1] - grand[2]} "
      f"failures={grand[1]} errors={grand[2]} skipped(@Ignore)={n}")
sys.exit(1 if (grand[1] or grand[2] or grand[0] == 0) else 0)
