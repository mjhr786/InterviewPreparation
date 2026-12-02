from gemini_agent.cli import build_parser, main


def test_cdp_url_default_and_browser_ignored():
    args = build_parser().parse_args(["section2"])
    assert args.cdp_url == "http://127.0.0.1:9222"
    assert args.browser == "chrome"
    assert args.provider == "chatgpt"
    assert args.surface == "auto"
    assert build_parser().parse_args(["section2", "--provider", "gemini"]).provider == "gemini"
    assert build_parser().parse_args(["section2", "--surface", "prompt"]).surface == "prompt"
    assert build_parser().parse_args(["section2", "--surface", "skills"]).surface == "skills"
    args = build_parser().parse_args(
        ["section2", "--cdp-url", "http://127.0.0.1:9333", "--browser", "msedge"]
    )
    assert args.cdp_url == "http://127.0.0.1:9333"
    assert args.browser == "msedge"
    assert build_parser().parse_args(["--login", "--restart-chrome"]).restart_chrome is True


def test_dry_run_section2(capsys):
    code = main(["section2", "--dry-run", "--start", "1", "--end", "3"])
    assert code == 0
    out = capsys.readouterr().out
    assert "content/section2/net-core-introduction/q001.md" in out
    assert "Q1" in out
    assert "What is .NET Core" in out


def test_missing_section_exits():
    assert main([]) == 2
