import hashlib,io,json,shutil,tarfile
from pathlib import Path
root=Path.cwd().resolve();package=root/'.site-bootstrap'
expected=json.loads((package/'files.json').read_text())
archive=b''.join(p.read_bytes() for p in sorted(package.glob('part-*')))
assert hashlib.sha256(archive).hexdigest()=='b5b734615dbc340988d138eb726264e58e3c08d661e27a3c26eac2e9ba66252a','Archive checksum mismatch'
with tarfile.open(fileobj=io.BytesIO(archive),mode='r:gz') as tar:
 for member in tar:
  assert member.isfile(),'Unexpected archive entry'
  target=(root/member.name).resolve()
  assert target.is_relative_to(root) and '.git' not in Path(member.name).parts,'Unsafe archive path'
  target.parent.mkdir(parents=True,exist_ok=True)
  target.write_bytes(tar.extractfile(member).read())
  target.chmod(member.mode & 0o777)
for row in expected:
 data=(root/row['path']).read_bytes()
 sha=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
 assert sha==row['sha'],'File checksum mismatch: '+row['path']
 if row['path'].endswith('.html'):
  assert b'name="robots" content="noindex, nofollow"' in data,'Missing indexing prohibition'
shutil.rmtree(package)
print('Restored and verified',len(expected),'website files. All HTML pages prohibit indexing.')
