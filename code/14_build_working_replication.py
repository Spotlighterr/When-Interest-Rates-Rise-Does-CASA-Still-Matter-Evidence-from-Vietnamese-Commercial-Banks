"""Package a local working snapshot, with hashes; explicitly not final submission."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,subprocess,zipfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--version',default='v1')
    parser.add_argument('--revision',default='HEAD')
    args=parser.parse_args();version=args.version
    revision=subprocess.check_output(['git','rev-parse','--verify',args.revision+'^{commit}'],cwd=ROOT,text=True).strip()
    if not version.isalnum():raise ValueError('Version must be alphanumeric')
    out=ROOT/'outputs/replication';out.mkdir(exist_ok=True)
    target=out/f'Group2_Phase2_WORKING_REPLICATION_{version}.zip'
    if target.exists():raise FileExistsError('Preserve existing package; select a new version')
    names=subprocess.check_output(['git','ls-tree','-r','--name-only','-z',revision],cwd=ROOT).decode('utf-8').split('\0')
    names=sorted(set(n for n in names if n and not n.startswith('outputs/replication/')))
    assert all('.venv/' not in n and '.R-library/' not in n and not n.endswith(('.lic','.exe')) for n in names)
    manifest=[]
    exploratory_statuses=sorted((ROOT/'outputs/exploratory_public_pilot').glob('*/run_status.json'))
    exploratory=json.loads(exploratory_statuses[-1].read_text(encoding='utf-8')) if exploratory_statuses else None
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        process=subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            for name in names:
                process.stdin.write((revision+':'+name+'\n').encode('utf-8'));process.stdin.flush()
                header=process.stdout.readline().split()
                if len(header)!=3 or header[1]!=b'blob':raise ValueError('Checkpoint blob unavailable: '+name)
                content=process.stdout.read(int(header[2]));assert len(content)==int(header[2])
                assert process.stdout.read(1)==b'\n'
                manifest.append(dict(path=name,bytes=len(content),sha256=hashlib.sha256(content).hexdigest()))
                z.writestr('Group2_Phase2_WORKING/'+name,content)
        finally:
            process.stdin.close();process.stdout.close()
            error=process.stderr.read();process.stderr.close()
            if process.wait()!=0:raise RuntimeError(error.decode('utf-8',errors='replace'))
        metadata=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),
          git_revision=revision,
          final_submission=False,descriptive_results_available=True,inferential_results_available=False,
          exploratory_real_data_point_fits=exploratory['fits'] if exploratory else 0,
          exploratory_hypothesis_inference=False,
          source='Tracked bytes from a fixed Git commit; working-tree edits are preserved outside the snapshot',files=manifest)
        z.writestr('Group2_Phase2_WORKING/SNAPSHOT_MANIFEST.json',json.dumps(metadata,ensure_ascii=False,indent=2))
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for row in manifest:assert hashlib.sha256(z.read('Group2_Phase2_WORKING/'+row['path'])).hexdigest()==row['sha256']
        # Original handoff integrity must hold independently of the new ZIP manifest.
        import csv,io
        originals=list(csv.DictReader(io.StringIO(z.read('Group2_Phase2_WORKING/MANIFEST_SHA256.csv').decode('utf-8-sig'))))
        for row in originals:
            assert hashlib.sha256(z.read('Group2_Phase2_WORKING/'+row['path'])).hexdigest()==row['sha256']
    result=dict(archive=target.relative_to(ROOT).as_posix(),files=len(manifest),bytes=target.stat().st_size,
      sha256=hashlib.sha256(target.read_bytes()).hexdigest(),crc_and_all_entry_hashes_verified=True,
      original_handoff_manifest_verified=True,git_revision=revision,
      fresh_machine_install_tested=False,final_submission=False)
    (out/f'working_replication_{version}.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
