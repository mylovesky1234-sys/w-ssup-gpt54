import sys, os, zipfile
orig, d, outp = sys.argv[1:4]
names = [i.filename for i in zipfile.ZipFile(orig).infolist()]
allf = []
for r, _, fs in os.walk(d):
    for f in fs: allf.append(os.path.relpath(os.path.join(r, f), d).replace(os.sep, '/'))
new = sorted(f for f in allf if f not in names)
order = []
for n in names:
    if n == 'Contents/section0.xml': order += new
    if n in allf: order.append(n)
for f in new:
    if f not in order: order.append(f)
with zipfile.ZipFile(outp, 'w') as z:
    for n in order:
        st = n == 'mimetype' or n.startswith('BinData/') or n == 'version.xml'
        z.write(os.path.join(d, n), n, zipfile.ZIP_STORED if st else zipfile.ZIP_DEFLATED)
print(order[:3], len(order))
