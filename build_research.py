"""把 research_data.json 和 portfolio_config.json 嵌進 research_template.html，產生 QQQ LEAP 組合研究頁。

輸出：
- output/research.html：給 Claude Artifact 發布用的片段
- site/research.html：給 GitHub Pages 的完整網頁（網址為 <訊號台網址>/research.html）

獨立於現有的回測與訊號程式：只讀 output/signal.json 取最近一次的 SPX 收盤價（沒有就留空，網頁上自行輸入）。
要讓排程一併部署這一頁，在 run_daily.py 的 ("daily_signal.py", "build_page.py") 後面加上 "build_research.py"。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
SITE = ROOT / "site"


def embed(obj):
    """轉成可安全放進 <script> 的 JSON 字串。"""
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def main():
    html = (ROOT / "research_template.html").read_text(encoding="utf-8")
    research = json.loads((ROOT / "research_data.json").read_text(encoding="utf-8"))
    portfolio = json.loads((ROOT / "portfolio_config.json").read_text(encoding="utf-8"))
    spx = None
    sig = OUT / "signal.json"
    if sig.exists():
        s = json.loads(sig.read_text(encoding="utf-8"))
        if s.get("spx"):
            spx = dict(spx=float(s["spx"]), day=s.get("signal_day", ""))
    for mark, obj in (("/*__RESEARCH__*/null", research), ("/*__PORTFOLIO__*/null", portfolio), ("/*__SPX__*/null", spx)):
        if mark not in html:
            raise SystemExit(f"research_template.html 找不到 {mark}")
        html = html.replace(mark, embed(obj))
    OUT.mkdir(exist_ok=True)
    SITE.mkdir(exist_ok=True)
    (OUT / "research.html").write_text(html, encoding="utf-8")
    head = ('<!doctype html>\n<html lang="zh-Hant">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<meta name="robots" content="noindex, nofollow">\n</head>\n<body>\n')
    (SITE / "research.html").write_text(head + html + "\n</body>\n</html>\n", encoding="utf-8")
    print("wrote", OUT / "research.html", "and", SITE / "research.html", len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
