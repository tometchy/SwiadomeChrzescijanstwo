from pathlib import Path
import yaml

ROOT=Path(__file__).resolve().parents[1]

def test_temporary_pages_url():
    cfg=yaml.safe_load((ROOT/'_config.yml').read_text())
    assert cfg['url']=='https://tometchy.github.io'
    assert cfg['baseurl']=='/SwiadomeChrzescijanstwo'
    assert not (ROOT/'CNAME').exists()

def test_deploy_keeps_integrity_gate():
    pages=(ROOT/'.github/workflows/pages.yml').read_text()
    assert 'scripts/strict_audit.py' in pages
    assert 'scripts/validate_build.py' in pages
    assert 'scripts/rebuild_large_assets.py' in pages
    assert 'actions/deploy-pages@v4' in pages
    assert 'migration-report.json' not in pages
    assert 'workflow_run:' not in pages
    assert not (ROOT/'.github/workflows/migrate-content.yml').exists()
    assert not (ROOT/'.github/workflows/recover-missing.yml').exists()
    assert not (ROOT/'.github/workflows/bootstrap.yml').exists()
