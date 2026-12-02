#!/usr/bin/env python3
"""改博客之前的开机自检：本地仓库、线上站点、essays 索引，三者对不对得上。

为什么要有这个脚本
------------------
2026-11-30 踩过一次：本地 WSL 副本落后 origin 4 个提交（少发 12 篇），而线上
早就 102 篇了。照旧基线改了一整轮模板，发现时全部作废重做。

`git status` 只会在执行过 fetch 之后才显示 behind；而「线上到底有几篇」更是
git 看不到的——GitHub Pages 的构建还要几十秒。所以三件事必须一起核：

  1. 仓库：fetch 之后 HEAD 与 origin/main 差几个提交，工作区有多少未提交改动；
  2. 线上：抓 https://www.cloudhan.me/categories/ 的篇目，与本地 _posts 比；
  3. 索引：essays.md 的 post_url 清单是否覆盖全部文章、有无断链与重复。

三种差异的含义不一样，别混：
  · 线上有、本地无  → 本地落后，先 pull，别动手；
  · 本地有、线上无  → 已改未推，或推了还没构建完（推 main 后约 20–105 秒）；
  · 双方都有但标题不同 → 线上还在跑旧构建，等一分钟再核。

用法
----
    python3 _tools/preflight.py            # 自检（不联网取远端，快）
    python3 _tools/preflight.py --fetch    # 额外 fetch 一次再比对（慢，SSH 不通时白等）
    python3 _tools/preflight.py --offline  # 只核仓库与索引，跳过线上抓取

退出码 0 = 可以开工；1 = 先同步再说。

2026-12-02 修：原来第 1 步无条件 `git fetch origin`，而 origin 是 SSH 且本机经常
被 RST；`capture_output` 下 git 被杀后孙进程仍握着管道，父进程读不到 EOF，脚本
会**无声挂死**（实测两次，200 秒/380 秒都没出结论）。现在默认不 fetch，要用
`--fetch` 明说，且 fetch 走 `timeout` + DEVNULL，不再可能卡住。

关于「顺序」：11-30 试过给每篇加 front matter `order`、把文末 prev/next 改成
同分类按 order 取，最后没采用——跨板块那个箭头是时间序造成的，han 判定不值得
改。所以这里不再核 order，只核 essays.md 这套手工序本身没断、没重、没漏。
"""

import collections
import html
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.cloudhan.me"
GIT = ["git", "-c", "safe.directory=*"]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) preflight/1.0"

# 书稿章节不进 essays.md（它有自己的 /vortex/ 目录页）
BOOK_CATEGORY = "漩涡之在"


def run(args, timeout=120):
    return subprocess.run(
        args, cwd=ROOT, capture_output=True, text=True, timeout=timeout
    )


def run_quiet(args, timeout=35):
    """跑一条会产生输出、又可能卡住的命令：不捕获管道，返回 exit code。

    捕获（PIPE）会在子进程被杀后仍等不到 EOF —— 孙进程（ssh、credential helper）
    继承写端就会一直挂。这里 stdout/stderr 直接丢 DEVNULL。
    """
    try:
        r = subprocess.run(args, cwd=ROOT, stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=timeout)
        return r.returncode
    except subprocess.TimeoutExpired:
        return 124


def local_posts():
    """本地 _posts 里已发布的文章：标题 → (slug, 分类)。"""
    posts = {}
    for name in sorted(os.listdir(os.path.join(ROOT, "_posts"))):
        if not name.endswith(".md"):
            continue
        raw = open(os.path.join(ROOT, "_posts", name), "rb").read()
        parts = raw.decode("utf-8", errors="replace").split("---")
        fm = parts[1] if len(parts) > 2 else ""
        if "published: false" in fm:
            continue
        title = ""
        category = ""
        for line in fm.split("\n"):
            line = line.strip("\r")
            if line.startswith("title:"):
                title = line.split(":", 1)[1].strip()
            elif line.startswith("categories:"):
                category = line.split("[", 1)[1].split("]", 1)[0].strip()
        if title:
            posts[title] = (name[:-3], category)
    return posts


def online_titles():
    """线上 /categories/ 页里每个分类下的文章标题。"""
    req = urllib.request.Request(SITE + "/categories/", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=45) as resp:
        page = resp.read().decode("utf-8", "replace")
    sections = {}
    parts = re.split(r'<h2 id="[^"]*">([^<]*)</h2>', page)
    for i in range(1, len(parts), 2):
        name = html.unescape(parts[i]).strip()
        body = parts[i + 1]
        items = re.findall(r'<a href="/[^"]+\.html">([^<]*)</a>', body)
        if items:
            sections[name] = [html.unescape(t).strip() for t in items]
    return sections


def essays_slugs():
    """essays.md 里手工排的清单：[(板块名, slug), ...]，按出现顺序。"""
    path = os.path.join(ROOT, "essays.md")
    text = open(path, encoding="utf-8", errors="replace").read().replace("\r\n", "\n")
    rows = []
    for seg in re.split(r"\n## ", text)[1:]:
        name = re.sub(r"（.*$", "", seg.split("\n", 1)[0]).strip()
        for slug in re.findall(r"post_url\s+(\S+?)\s*%\}", seg):
            rows.append((name, slug))
    return rows


def main():
    offline = "--offline" in sys.argv
    do_fetch = "--fetch" in sys.argv
    blocking = []

    # 1. 仓库
    print("[1] 仓库")
    if do_fetch:
        # 输出一律丢 DEVNULL：一旦捕获成管道，git 被 timeout 杀掉后 ssh 孙进程
        # 还握着写端，read 永远等不到 EOF —— 脚本会挂死且不给任何提示。
        rc = run_quiet(["timeout", "25", "git", "-c", "safe.directory=*",
                        "fetch", "origin", "--quiet"], timeout=35)
        if rc != 0:
            print(f"    ! fetch 未成功（rc={rc}），下面用本地 origin/main 引用判断")
    else:
        print("    · 未联网核对远端（加 --fetch 才 fetch）")
    try:
        out = run(GIT + ["rev-list", "--left-right", "--count", "HEAD...origin/main"])
        # --left-right 输出「只在 HEAD 的 / 只在 origin/main 的」= ahead / behind，
        # 原来写反了：把本地没推的提交报成「本地落后，先 pull」。
        ahead, behind = (int(x) for x in out.stdout.split())
        dirty = len(run(GIT + ["status", "--porcelain"]).stdout.strip().splitlines())
        if behind:
            blocking.append(f"本地落后 origin/main {behind} 个提交，先 git pull --ff-only")
            print(f"    ✗ behind {behind} / ahead {ahead} / 未提交 {dirty} 处")
        else:
            print(f"    ✓ behind 0 / ahead {ahead} / 未提交 {dirty} 处")
        if ahead:
            print(f"    · 本地有 {ahead} 个提交没推，线上还不是这份内容")
    except Exception as exc:  # 网络、git 都可能失败
        print(f"    ! 取不到远端状态：{exc}")
        print("      （离线也能改，但先手工确认 git status -sb）")


    # 2. 线上
    local = local_posts()
    if offline:
        print("[2] 线上（--offline 跳过）")
    else:
        print("[2] 线上")
        try:
            sections = online_titles()
            online = {t for items in sections.values() for t in items}
            print("    " + " · ".join(f"{k} {len(v)}" for k, v in sections.items()))
            only_online = online - set(local)
            only_local = set(local) - online
            if only_online:
                blocking.append(f"线上比本地多 {len(only_online)} 篇，先同步")
                print(f"    ✗ 线上有、本地无 {len(only_online)} 篇：")
                for t in sorted(only_online)[:12]:
                    print(f"        · {t}")
            if only_local:
                print(f"    · 本地有、线上无 {len(only_local)} 篇（已改未推，或构建还没跑完）：")
                for t in sorted(only_local)[:12]:
                    print(f"        · {t}")
            if not only_online and not only_local:
                print(f"    ✓ 线上 {len(online)} 篇 = 本地 {len(local)} 篇")
        except Exception as exc:
            print(f"    ! 抓不到线上：{exc}")
            print("      （公开页只读抓取即可；抓不到不代表线上有问题）")

    # 3. 索引
    print("[3] 索引 (essays.md)")
    rows = essays_slugs()
    per_section = collections.Counter(name for name, _ in rows)
    print("    " + " · ".join(f"{k} {v}" for k, v in per_section.items()))

    slugs = collections.Counter(slug for _, slug in rows)
    known = {slug for slug, _ in local.values()}
    broken = sorted(s for s in slugs if s not in known)
    dup = sorted(s for s, n in slugs.items() if n > 1)

    if broken:
        blocking.append(f"essays.md 有 {len(broken)} 条 post_url 指向不存在的文章，改站前先修")
        print(f"    ✗ 断链 {len(broken)} 条：")
        for s in broken:
            print(f"        · {s}")
    if dup:
        print(f"    ✗ 重复收录 {len(dup)} 条（同一篇写了两遍）：")
        for s in dup:
            print(f"        · {s}")

    expected = {slug for slug, cat in local.values() if cat != BOOK_CATEGORY}
    unindexed = sorted(expected - set(slugs))
    if unindexed:
        print(f"    · 未进索引 {len(unindexed)} 篇（书稿章节不计；新写的文章要挂进 essays.md）：")
        for s in unindexed[:12]:
            print(f"        · {s}")
    if not broken and not dup and not unindexed:
        print(f"    ✓ {len(rows)} 条全部落位：无断链、无重复、无遗漏")

    print()
    if blocking:
        print("结论：别动手，先处理 ——")
        for b in blocking:
            print("  ·", b)
        return 1
    print("结论：仓库、线上、索引三者对得上，可以开工。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
