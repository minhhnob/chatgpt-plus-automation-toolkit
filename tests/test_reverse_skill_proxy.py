from pathlib import Path

from reverse_skill_proxy import build_router_markdown, sync_reverse_skills


def test_sync_reverse_skills_generates_manifest_router_and_agents(tmp_path: Path) -> None:
    reverse_root = tmp_path / "reverse-skill"
    (reverse_root / "reverse-engineering").mkdir(parents=True)
    (reverse_root / "reverse-engineering" / "SKILL.md").write_text("# Reverse\n", encoding="utf-8")

    orchestrator_root = tmp_path / "ctf-sandbox-orchestrator"
    (orchestrator_root / "competition-web-runtime").mkdir(parents=True)
    (orchestrator_root / "competition-web-runtime" / "SKILL.md").write_text("# Web\n", encoding="utf-8")

    bundle_dir = tmp_path / "bundle"
    workspace_dir = tmp_path / "workspace"
    summary = sync_reverse_skills(
        bundle_dir=bundle_dir,
        source_roots=[reverse_root, orchestrator_root],
        emit_workspace_agents=workspace_dir,
    )

    assert summary.copied_skill_directories == 2
    assert (bundle_dir / "MANIFEST.json").exists()
    assert (bundle_dir / "ROUTER.vi.md").exists()
    assert (workspace_dir / "AGENTS.md").exists()
    assert (bundle_dir / "reverse-skill" / "reverse-engineering" / "SKILL.md").exists()
    assert (bundle_dir / "ctf-sandbox-orchestrator" / "competition-web-runtime" / "SKILL.md").exists()


def test_sync_reverse_skills_tolerates_missing_sources(tmp_path: Path) -> None:
    bundle_dir = tmp_path / "bundle"
    missing_root = tmp_path / "missing-source"

    summary = sync_reverse_skills(bundle_dir=bundle_dir, source_roots=[missing_root])

    assert summary.copied_skill_directories == 0
    assert str(missing_root.resolve()) in summary.missing_source_roots
    assert (bundle_dir / "MANIFEST.json").read_text(encoding="utf-8")
    router_text = (bundle_dir / "ROUTER.vi.md").read_text(encoding="utf-8")
    assert "ctf-sandbox-orchestrator" in router_text


def test_build_router_markdown_mentions_fallback_and_routes() -> None:
    text = build_router_markdown([], [Path("/tmp/source")])

    assert "fallback" in text.lower()
    assert "/tmp/source" in text
