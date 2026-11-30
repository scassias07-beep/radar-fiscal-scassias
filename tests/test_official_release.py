from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"


def test_official_release_has_no_preview_or_homologation_markers():
    html = INDEX.read_text(encoding="utf-8").casefold()

    forbidden = (
        "preview fase 3",
        "nova experiência visual em homologação",
        "produção não alterada",
        "product shell preview",
    )

    assert all(marker not in html for marker in forbidden)


def test_official_release_preserves_core_dashboard_structure():
    html = INDEX.read_text(encoding="utf-8")

    required = (
        'id="productNav"',
        'id="navToggle"',
        'id="kpis"',
        'id="executive"',
        'id="feed"',
        "carregarFeedPublico",
    )

    assert all(marker in html for marker in required)
