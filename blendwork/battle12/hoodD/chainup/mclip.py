import json,sys
for f in sys.argv[1:]:
    print(f.split('/')[-1])
    for l in open(f):
        if not l.startswith('MEAS '): continue
        r=json.loads(l[5:]); print('  %-20s fr %3d  white %3d %5.1f  hood %3d %5.1f  banner %3d %5.1f  belt %2d %5.1f  paul %3d %5.1f  body %3d %5.1f  link %.2f'%(r['clip'],r['frames'],r['white']['frames'],r['white']['depth_mm'],r['hood']['frames'],r['hood']['depth_mm'],r['banner']['frames'],r['banner']['depth_mm'],r['belt']['frames'],r['belt']['depth_mm'],r['pauldron']['frames'],r['pauldron']['depth_mm'],r['body']['frames'],r['body']['depth_mm'],r['link_mm']))
