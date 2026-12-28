"""把重绘的原书图注入章节页，并把正文里的「图 X.Y」改成指向图的链接。

用法（在仓库根目录）：
    python3 tools/bookfigs/build.py            # 处理全部章节
    python3 tools/bookfigs/build.py 6 7        # 只处理第 6、7 章
    python3 tools/bookfigs/build.py --report   # 只列出还没有配图的引用

图的定义在 tools/bookfigs/chK.py 里：FIGS = [dict(num="6.4", svg=..., caption="...", after=None)]。
  after：可选，一段在页面里唯一的文字；图插在这段文字所在的顶层块后面。默认插在正文第一次提到它的块后面。
互动图已经演示过的原书图记在 widgets.json（{图号: [页面, data-widget 名]}），只加锚点和链接，不重画。
可以重复运行：注入的内容夹在 <!-- bookfig X.Y --> 标记之间，每次先删掉再重新插入。
"""
import importlib.util, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).resolve().parent
PAGES = {int(re.search(r"ch(\d+)-", p.name).group(1)): p for p in ROOT.glob("part*/ch*-*.html")}

NUM = r"\d+\.\d+[a-z]?"
SEP = r"\s*(?:/|、|,|，|和|与|及|–|—|-|~|～)\s*"
PAT = re.compile(rf"(图\s*|Fig\.?\s*|Figure\s+)({NUM}(?:{SEP}{NUM})*)")
BLOCK_RE = re.compile(r"\n?<!-- bookfig (\S+) -->.*?<!-- /bookfig \1 -->\n?", re.S)
SKIP = {"script", "style", "figure", "a", "head", "title", "textarea", "nav", "svg", "button", "select", "option", "code", "pre"}
NOPLACE = {"h1", "h2", "h3", "h4", "h5", "h6", "header", "footer"}
CONTAINERS = {"section", "main", "article", "body"}
VOID = {"br", "img", "hr", "input", "meta", "link", "source", "wbr", "col", "area", "base", "path", "line", "rect", "circle", "polygon", "polyline", "ellipse", "use"}
# 标签名后只能跟空白、/ 或 >；像公式里的 $1<i<m$ 那样的 < 当普通文字
TOKEN = re.compile(r"<!--.*?-->|<(/?)([a-zA-Z][\w:-]*)((?:\s[^>]*)?/?)>|<|[^<]+", re.S)


def wref(name):
    """widgets.json 里的名字：data-widget 名（加 w- 前缀作锚点），或以 # 开头的现成元素 id。"""
    return name if name.startswith("#") else "#w-" + name


def chap_of(num):
    return int(num.split(".")[0])


def fid(num):
    return "fig-" + re.sub(r"[^0-9a-z]+", "-", num)


def load_figs():
    figs = {}
    for f in sorted(HERE.glob("ch*.py")):
        spec = importlib.util.spec_from_file_location(f.stem, f)
        mod = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(HERE))
        spec.loader.exec_module(mod)
        for d in getattr(mod, "FIGS", []):
            d.setdefault("after", None)
            figs[d["num"]] = d
    return figs


def tokens(html):
    for m in TOKEN.finditer(html):
        yield m


def scan(html):
    """返回正文里每次提及：(match 的起止, 图号列表, 可放图的位置)。"""
    stack = []  # (tag, start)
    out = []
    for m in tokens(html):
        s = m.group(0)
        if s.startswith("<!--"):
            continue
        if m.group(2):
            tag = m.group(2).lower()
            if m.group(1):  # 结束标签
                for i in range(len(stack) - 1, -1, -1):
                    if stack[i][0] == tag:
                        del stack[i:]
                        break
            elif tag not in VOID and not m.group(3).rstrip().endswith("/"):
                stack.append((tag, m.start()))
            continue
        tags = [t for t, _ in stack]
        if any(t in SKIP for t in tags) or any('class="box-title"' in html[s0:s0 + 40] for _, s0 in stack):
            continue
        for pm in PAT.finditer(s):
            nums = re.findall(NUM, pm.group(2))
            # 顶层块：最近的 section/main/article/body 下面的那一层
            top = None
            for i in range(len(stack) - 1, -1, -1):
                if stack[i][0] in CONTAINERS:
                    top = stack[i + 1] if i + 1 < len(stack) else None
                    break
            placeable = top is not None and not any(t in NOPLACE for t in tags) and "class=\"widget" not in html[top[1]:top[1] + 80]
            out.append((m.start() + pm.start(), m.start() + pm.end(), pm, nums, top if placeable else None))
    return out


def block_end(html, start):
    """从 start 处的开始标签出发，找到它对应的结束标签之后的位置。"""
    depth = 0
    first = None
    for m in TOKEN.finditer(html, start):
        if not m.group(2) or m.group(0).startswith("<!--"):
            continue
        tag = m.group(2).lower()
        if first is None:
            first = tag
        if tag != first:
            continue
        if m.group(1):
            depth -= 1
            if depth == 0:
                return m.end()
        elif not m.group(3).rstrip().endswith("/"):
            depth += 1
    raise ValueError("unclosed block at %d" % start)


BOOK = "https://lavalle.pl/planning/"

# 自包含页面的变量映射：把共用样式表里配图用到的变量指到页面自己的变量上
SELF_CONTAINED_ALIAS = {
    "ch3-geometric-representations.html": """.bookfig {
  --text: var(--fg); --text-2: var(--muted); --surface-2: var(--code-bg); --surface-3: var(--grid);
  --border: var(--line); --border-strong: var(--grid-axis); --c-grid: var(--grid); --radius: 10px;
  --c-wall: var(--obs); --c-path: var(--obs); --c-start: var(--world); --bad: var(--accent);
  --c-current: var(--warn); --c-alive: var(--warn); --c-goal: var(--accent); --ok: var(--obs);
  --c-alive2: #8b5cf6; --c-dead2: rgba(139, 92, 246, .16);
  --accent-soft: rgba(31, 95, 168, .14); --ok-soft: var(--shade); --bad-soft: var(--shade-robot);
  --warn-soft: rgba(224, 178, 90, .25);
  --font: var(--font-body); --font-serif: var(--font-display);
}""",
}


def fig_html(d, note=""):
    cap = d["caption"]
    if d.get("photo"):  # 原书是照片 / 3D 渲染：不重绘，写清内容并给出直达原书页的链接
        pdf, page = d["photo"]
        body = (f'<div class="bf-photo"><p>{d["desc"]}</p>'
                f'<a href="{BOOK}{pdf}#page={page}" target="_blank" rel="noopener">在原书 PDF 里看这张图（{pdf} 第 {page} 页）↗</a></div>')
        kind = d.get("kind", "原书照片，未重绘")
    elif d.get("html"):  # 伪代码、表格之类，用 HTML 排版
        body, kind = d["html"], d.get("kind", "据原书重排")
    else:
        body, kind = d["svg"], "据原书重绘"
    # 小图不要被拉伸得太大：最大显示宽度 ≈ 画布宽度 × 1.15（上限 680）
    style = ""
    m = re.search(r'viewBox="0 0 ([\d.]+) ', body)
    if m and float(m.group(1)) * 1.15 < 680:
        style = f' style="max-width:{round(float(m.group(1)) * 1.15)}px"'
    return (f'<!-- bookfig {d["num"]} -->\n<figure class="bookfig" id="{fid(d["num"])}"{style}>{body}'
            f'<figcaption><b>图 {d["num"]}</b>（{kind}）：{cap}{note}</figcaption></figure>\n'
            f'<!-- /bookfig {d["num"]} -->\n')


def rel(from_page, to_page):
    a, b = from_page.parent, to_page
    return b.name if a == b.parent else f"../{b.parent.name}/{b.name}"


ANCHORS = {}   # 图号 → 页面里已有 id="fig-X-Y" 的那一页（运行前扫描全站）


def scan_anchors():
    for p in PAGES.values():
        for m in re.finditer(r'\bid="fig-(\d+)-(\d+)"', p.read_text(encoding="utf-8")):
            ANCHORS.setdefault(f"{m.group(1)}.{m.group(2)}", p)


def build(chapters, figs, widgets, report=False):
    todo = {}
    scan_anchors()
    for K in chapters:
        page = PAGES[K]
        html = page.read_text(encoding="utf-8")
        html = BLOCK_RE.sub("", html)
        # 拆掉上一次加的图号链接，从头重新计算（保证重复运行结果一致）
        html = re.sub(r'<a class="figref" href="[^"]*">(.*?)</a>', r"\1", html)
        # 自包含页面（不引用 assets/style.css，如第 3 章）：注入一份配图样式，并把变量映射到页面自己的配色
        html = re.sub(r"<!-- bookfig-css -->.*?<!-- /bookfig-css -->\n?", "", html, flags=re.S)
        if "assets/style.css" not in html:
            css = (ROOT / "assets/style.css").read_text(encoding="utf-8")
            css = css[css.index("/* ---------- 原书图重绘"):]
            alias = SELF_CONTAINED_ALIAS.get(page.name, "")
            html = html.replace("</head>", f"<!-- bookfig-css -->\n<style>\n{alias}\n{css}</style>\n<!-- /bookfig-css -->\n</head>", 1)
        # 互动图锚点
        for num, (wpage, wname) in widgets.items():
            if wpage == str(page.relative_to(ROOT)) and not wname.startswith("#"):
                html = re.sub(rf'<div class="widget([^"]*)" data-widget="{re.escape(wname)}"(?! id=)',
                              rf'<div class="widget\1" data-widget="{wname}" id="w-{wname}"', html, count=1)

        here = str(page.relative_to(ROOT))

        def target(num):
            base = re.match(r"\d+\.\d+", num).group(0)
            if base in placed:                                   # 本页有这张图（本章的，或别章的副本）
                return "#" + fid(base)
            if base in widgets and widgets[base][0] == here:     # 本页的互动图
                return wref(widgets[base][1])
            owner = PAGES.get(chap_of(base))
            if base in figs and owner and owner != page:         # 别章补画的图
                return rel(page, owner) + "#" + fid(base)
            if base in widgets:                                  # 别章的互动图
                return rel(page, ROOT / widgets[base][0]) + wref(widgets[base][1])
            if base in ANCHORS and ANCHORS[base] != page:        # 别章页面里原有的算法框 / 重画
                return rel(page, ANCHORS[base]) + "#" + fid(base)
            return None

        # 0) 页面里原本就有的原书图（如「图 2.4 · FORWARD SEARCH」算法框）：加锚点，算作已放置
        placed = set()

        def add_box_id(m):
            num = re.match(r"\d+\.\d+", m.group(3)).group(0)
            placed.add(num)
            return f'<div class="{m.group(1)}" id="{fid(num)}">{m.group(2)}'
        html = re.sub(r'<div class="(box[^"]*)">(\s*<div class="box-title">[^<]*?图\s*)(\d+\.\d+)',
                      lambda m: add_box_id(m) + m.group(3), html)
        for m in re.finditer(r'<div class="box[^"]*" id="fig-([\d-]+)">', html):
            placed.add(m.group(1).replace("-", ".", 1))
        # 页面里原本就有的重画（内联 SVG，后面紧跟一行「图 X.Y …」的小字说明）：给 SVG 加锚点
        def add_svg_id(m):
            num = m.group(3)
            placed.add(num)
            return f'<svg id="{fid(num)}"{m.group(1)}>{m.group(2)}{num}'
        html = re.sub(r'<svg(?![^>]*\bid=)([^>]*)>((?:(?!<svg).)*?</svg>\s*(?:</div>\s*)?<p class="small[^"]*"[^>]*>\s*(?:<[^>]+>\s*)*(?:图|Fig\.?)\s*)(\d+\.\d+)',
                      add_svg_id, html, flags=re.S)
        # 页面里原有的 <figure>，<figcaption> 以「图 X.Y」开头
        def add_figure_id(m):
            num = m.group(3)
            placed.add(num)
            return f'<figure id="{fid(num)}"{m.group(1)}>{m.group(2)}{num}'
        html = re.sub(r'<figure(?![^>]*\bid=)([^>]*)>((?:(?!</figure>).)*?<figcaption[^>]*>\s*(?:<[^>]+>\s*)*图\s*)(\d+\.\d+)',
                      add_figure_id, html, flags=re.S)
        for m in re.finditer(r'<figure id="fig-(\d+)-(\d+)"', html):
            placed.add(f"{m.group(1)}.{m.group(2)}")
        # 图注写在 SVG 里面（<text>图 X.Y：…</text>）的重画
        html = re.sub(r'<svg(?![^>]*\bid=)([^>]*)>((?:(?!</svg>).)*?<text[^>]*>\s*图\s*)(\d+\.\d+)(?=\s*[：:])',
                      add_svg_id, html, flags=re.S)
        for m in re.finditer(r'<svg id="fig-(\d+)-(\d+)"', html):
            placed.add(f"{m.group(1)}.{m.group(2)}")
        # 同样的写法用在表格上（如图 8.1）：表格外层 div 后面紧跟「图 X.Y …」的小字说明
        def add_table_id(m):
            num = m.group(2)
            placed.add(num)
            return f'<div class="table-wrap" id="{fid(num)}">{m.group(1)}{num}'
        html = re.sub(r'<div class="table-wrap">((?:(?!<div class="table-wrap").)*?</table>\s*</div>\s*<p class="small[^"]*"[^>]*>\s*(?:<[^>]+>\s*)*(?:图|Fig\.?)\s*)(\d+\.\d+)',
                      add_table_id, html, flags=re.S)
        for m in re.finditer(r'<div class="table-wrap" id="fig-(\d+)-(\d+)"', html):
            placed.add(f"{m.group(1)}.{m.group(2)}")

        # 1) 插图：每张图放在第一次「可放置」的提及之后
        mentions = scan(html)
        inserts = {}
        for (_, _, _, nums, top) in mentions:
            for n in nums:
                base = re.match(r"\d+\.\d+", n).group(0)
                if base in placed or base not in figs:
                    continue
                if base in widgets and widgets[base][0] == str(page.relative_to(ROOT)):
                    continue
                d = figs[base]
                if chap_of(base) != K and base in widgets:
                    continue  # 别章已经有互动图：只链接
                pos = None
                if d.get("after") and chap_of(base) == K:
                    i = html.find(d["after"])
                    if i < 0:
                        raise SystemExit(f"ch{K} {base}: after 文本没找到：{d['after']!r}")
                    pos = _top_end_for_offset(html, i)
                elif top is not None:
                    pos = block_end(html, top[1])
                if pos is None:
                    continue
                note = ""
                if chap_of(base) != K:
                    note = f'<span class="bf-note">（第 {chap_of(base)} 章的图，放在这里方便对照）</span>'
                inserts.setdefault(pos, []).append(fig_html(d, note))
                placed.add(base)
        for pos in sorted(inserts, reverse=True):
            html = html[:pos] + "\n" + "".join(inserts[pos]) + html[pos:]
        for num, d in figs.items():
            if chap_of(num) == K and num not in placed and not (num in widgets and widgets[num][0] == here):
                print(f"  警告 ch{K}: 图 {num} 已定义，但页面里没有可放置的提及，没插进去")

        # 2) 链接
        out, last = [], 0
        for (s, e, pm, nums, _) in scan(html):
            pre, body = pm.group(1), pm.group(2)
            pieces, cur, first = [], 0, True
            for nm in re.finditer(NUM, body):
                t = target(nm.group(0))
                gap = body[cur:nm.start()]          # 编号前的分隔符（第一个编号前为空）
                lead = pre if first else ""          # 「图 」只跟着第一个编号
                if t:
                    if first:
                        pieces.append(f'<a class="figref" href="{t}">{lead}{nm.group(0)}</a>')
                    else:
                        pieces.append(f'{gap}<a class="figref" href="{t}">{nm.group(0)}</a>')
                else:
                    pieces.append(lead + gap + nm.group(0))
                    todo.setdefault(K, set()).add(re.match(r"\d+\.\d+", nm.group(0)).group(0))
                cur, first = nm.end(), False
            pieces.append(body[cur:])
            out.append(html[last:s] + "".join(pieces))
            last = e
        out.append(html[last:])
        html = "".join(out)
        if not report:
            page.write_text(html, encoding="utf-8")
    return todo


def _top_end_for_offset(html, offset):
    """offset 所在的顶层块（section/main/article/body 下一层）的结束位置。"""
    stack = []
    for m in TOKEN.finditer(html):
        if m.start() > offset:
            break
        if not m.group(2) or m.group(0).startswith("<!--"):
            continue
        tag = m.group(2).lower()
        if m.group(1):
            for i in range(len(stack) - 1, -1, -1):
                if stack[i][0] == tag:
                    del stack[i:]
                    break
        elif tag not in VOID and not m.group(3).rstrip().endswith("/"):
            stack.append((tag, m.start()))
    for i in range(len(stack) - 1, -1, -1):
        if stack[i][0] in CONTAINERS and i + 1 < len(stack):
            return block_end(html, stack[i + 1][1])
    raise ValueError("no top block")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    report = "--report" in sys.argv
    chapters = [int(a) for a in args] or sorted(PAGES)
    figs = load_figs()
    wfile = HERE / "widgets.json"
    widgets = json.loads(wfile.read_text()) if wfile.exists() else {}
    todo = build(chapters, figs, widgets, report)
    for K in chapters:
        miss = sorted(todo.get(K, ()), key=lambda s: [int(x) for x in s.split(".")])
        own = [n for n in miss if chap_of(n) == K]
        oth = [n for n in miss if chap_of(n) != K]
        print(f"ch{K}: 还没有配图 本章 {len(own)} {own}  跨章 {len(oth)} {oth}")
