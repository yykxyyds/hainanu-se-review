#!/usr/bin/env python3
"""棋盘覆盖问题笔记（分治法，含SVG分步图解）"""
import sys, os, asyncio
sys.stdout.reconfigure(encoding='utf-8')
from playwright.async_api import async_playwright

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
@page { margin: 18mm 16mm; }
body {
  font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
  font-size: 11pt; line-height: 1.7; color: #1a1a1a; max-width: 800px; margin: 0 auto;
}
h1 { font-size: 20pt; color: #1a5276; text-align: center; border-bottom: 3px solid #1a5276; padding-bottom: 8pt; }
h2 { font-size: 14pt; color: #1a5276; margin-top: 20pt; padding-left: 6pt; border-left: 4px solid #1a5276; }
h3 { font-size: 12pt; color: #2c3e50; margin-top: 14pt; }
.rule-box { background: #eaf2f8; border: 1px solid #aed6f1; border-radius: 6pt; padding: 10pt 14pt; margin: 10pt 0; }
.rule-box strong { color: #1a5276; }
.tag { display: inline-block; background: #d4efdf; color: #1e8449; padding: 1pt 8pt; border-radius: 3pt; font-weight: 700; font-size: 10pt; }
.complexity { text-align: center; background: #fef9e7; border: 1px solid #f9e79f; border-radius: 6pt; padding: 8pt; margin: 10pt 0; font-size: 11pt; }
</style>
</head>
<body>

<h1>棋盘覆盖问题 · 分治法</h1>

<h2>一、问题描述</h2>

<p><strong>棋盘</strong>：2<sup>k</sup> × 2<sup>k</sup> 的方格棋盘，恰好有 <strong>1 个特殊方格</strong>（被挖掉或标记）。</p>
<p><strong>骨牌</strong>：L 形三格骨牌，覆盖 3 个连续方格（4 种旋转形态：└ ┘ ┌ ┐）。</p>
<p><strong>目标</strong>：用 L 型骨牌完全覆盖棋盘上除特殊格之外的所有格子，骨牌不重叠、不越界。</p>

<h3>L 型骨牌的四种形态</h3>
<svg width="320" height="90" viewBox="0 0 320 90" style="display:block;margin:4px auto;">
  <rect x="20" y="20" width="20" height="20" fill="#f5b7b1" stroke="#c0392b" stroke-width="1.5"/>
  <rect x="40" y="20" width="20" height="20" fill="#f5b7b1" stroke="#c0392b" stroke-width="1.5"/>
  <rect x="20" y="40" width="20" height="20" fill="#f5b7b1" stroke="#c0392b" stroke-width="1.5"/>
  <text x="30" y="78" text-anchor="middle" font-size="9" fill="#555">└ 形</text>

  <rect x="100" y="20" width="20" height="20" fill="#aed6f1" stroke="#2980b9" stroke-width="1.5"/>
  <rect x="100" y="40" width="20" height="20" fill="#aed6f1" stroke="#2980b9" stroke-width="1.5"/>
  <rect x="120" y="40" width="20" height="20" fill="#aed6f1" stroke="#2980b9" stroke-width="1.5"/>
  <text x="110" y="78" text-anchor="middle" font-size="9" fill="#555">┘ 形</text>

  <rect x="190" y="20" width="20" height="20" fill="#f9e79f" stroke="#f1c40f" stroke-width="1.5"/>
  <rect x="190" y="40" width="20" height="20" fill="#f9e79f" stroke="#f1c40f" stroke-width="1.5"/>
  <rect x="170" y="20" width="20" height="20" fill="#f9e79f" stroke="#f1c40f" stroke-width="1.5"/>
  <text x="185" y="78" text-anchor="middle" font-size="9" fill="#555">┌ 形</text>

  <rect x="270" y="40" width="20" height="20" fill="#d2b4de" stroke="#8e44ad" stroke-width="1.5"/>
  <rect x="250" y="20" width="20" height="20" fill="#d2b4de" stroke="#8e44ad" stroke-width="1.5"/>
  <rect x="270" y="20" width="20" height="20" fill="#d2b4de" stroke="#8e44ad" stroke-width="1.5"/>
  <text x="265" y="78" text-anchor="middle" font-size="9" fill="#555">┐ 形</text>
</svg>

<h2>二、分治策略</h2>

<h3>核心思想</h3>
<div class="rule-box">
<strong>分三步：</strong><br>
① <strong>分</strong>：将 2<sup>k</sup> × 2<sup>k</sup> 棋盘分成 4 个 2<sup>k-1</sup> × 2<sup>k-1</sup> 子棋盘<br>
② <strong>造特殊格</strong>：在棋盘十字中心放一块 L 骨牌，使其覆盖不含特殊格的三个子棋盘各一角<br>
③ <strong>递归</strong>：四个子棋盘各自递归填充（每个子棋盘现在都有一个特殊格了）<br><br>
<span style="font-size:10pt;color:#888;">递归出口：2×2 棋盘（k=1），只剩 3 格，直接放一个 L 骨牌覆盖</span>
</div>

<h3>分步图解（k=2, 4×4 棋盘）</h3>

<!-- Step 1: 初始棋盘 -->
<svg width="620" height="260" viewBox="0 0 620 260" style="display:block;margin:8px auto;">
  <text x="80" y="22" text-anchor="middle" font-size="12" font-weight="700" fill="#555">Step 1: 初始 4×4 棋盘</text>
  <text x="420" y="22" text-anchor="middle" font-size="12" font-weight="700" fill="#555">Step 2: 分成 4 个子棋盘</text>

  <!-- 左图：初始 -->
  <g transform="translate(0,32)">
    <rect x="0" y="0" width="160" height="160" fill="none" stroke="#2c3e50" stroke-width="2"/>
    <line x1="0" y1="40" x2="160" y2="40" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="0" y1="80" x2="160" y2="80" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="0" y1="120" x2="160" y2="120" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="40" y1="0" x2="40" y2="160" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="80" y1="0" x2="80" y2="160" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="120" y1="0" x2="120" y2="160" stroke="#bdc3c7" stroke-width="0.5"/>
    <!-- 特殊格 (1,1) -->
    <rect x="0" y="0" width="40" height="40" fill="#e74c3c" stroke="#c0392b" stroke-width="2"/>
    <text x="20" y="24" text-anchor="middle" font-size="10" fill="white" font-weight="700">★</text>
  </g>

  <!-- 右图：分四块 -->
  <g transform="translate(340,32)">
    <!-- 分界线（十字加粗） -->
    <line x1="80" y1="0" x2="80" y2="160" stroke="#e67e22" stroke-width="3"/>
    <line x1="0" y1="80" x2="160" y2="80" stroke="#e67e22" stroke-width="3"/>
    <!-- 格子线 -->
    <line x1="0" y1="40" x2="160" y2="40" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="0" y1="120" x2="160" y2="120" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="40" y1="0" x2="40" y2="160" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="120" y1="0" x2="120" y2="160" stroke="#bdc3c7" stroke-width="0.5"/>
    <rect x="80" y="0" width="1" height="160" fill="#e67e22"/>
    <rect x="0" y="80" width="160" height="1" fill="#e67e22"/>
    <!-- 特殊格 -->
    <rect x="0" y="0" width="40" height="40" fill="#e74c3c" stroke="#c0392b" stroke-width="2"/>
    <text x="20" y="24" text-anchor="middle" font-size="10" fill="white" font-weight="700">★</text>
    <!-- 象限标记 -->
    <text x="40" y="50" font-size="9" fill="#888">① 有★</text>
    <text x="110" y="18" font-size="9" fill="#888">② 无★</text>
    <text x="110" y="110" font-size="9" fill="#888">③ 无★</text>
    <text x="20" y="110" font-size="9" fill="#888">④ 无★</text>
  </g>
</svg>

<!-- Step 3: 中心放L -->
<svg width="620" height="260" viewBox="0 0 620 260" style="display:block;margin:8px auto;">
  <text x="80" y="22" text-anchor="middle" font-size="12" font-weight="700" fill="#555">Step 3: 中心放一块 L 骨牌</text>
  <text x="420" y="22" text-anchor="middle" font-size="12" font-weight="700" fill="#555">Step 4: 递归填充 4 个子棋盘</text>

  <!-- 左图：中心L -->
  <g transform="translate(0,32)">
    <line x1="80" y1="0" x2="80" y2="160" stroke="#e67e22" stroke-width="3"/>
    <line x1="0" y1="80" x2="160" y2="80" stroke="#e67e22" stroke-width="3"/>
    <line x1="0" y1="40" x2="160" y2="40" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="0" y1="120" x2="160" y2="120" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="40" y1="0" x2="40" y2="160" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="120" y1="0" x2="120" y2="160" stroke="#bdc3c7" stroke-width="0.5"/>
    <!-- 特殊格 -->
    <rect x="0" y="0" width="40" height="40" fill="#e74c3c" stroke="#c0392b" stroke-width="2"/>
    <text x="20" y="24" text-anchor="middle" font-size="10" fill="white" font-weight="700">★</text>
    <!-- 中心L骨牌 - 覆盖②③④各一角 -->
    <rect x="80" y="60" width="40" height="20" fill="#aed6f1" stroke="#2980b9" stroke-width="1.5"/>
    <rect x="100" y="80" width="20" height="40" fill="#aed6f1" stroke="#2980b9" stroke-width="1.5"/>
    <text x="110" y="86" text-anchor="middle" font-size="8" fill="#2980b9">L</text>
  </g>

  <!-- 右图：4个子棋盘递归 -->
  <g transform="translate(340,32)">
    <line x1="80" y1="0" x2="80" y2="160" stroke="#e67e22" stroke-width="3"/>
    <line x1="0" y1="80" x2="160" y2="80" stroke="#e67e22" stroke-width="3"/>
    <line x1="0" y1="40" x2="160" y2="40" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="0" y1="120" x2="160" y2="120" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="40" y1="0" x2="40" y2="160" stroke="#bdc3c7" stroke-width="0.5"/>
    <line x1="120" y1="0" x2="120" y2="160" stroke="#bdc3c7" stroke-width="0.5"/>
    <rect x="80" y="0" width="1" height="160" fill="#e67e22"/>
    <rect x="0" y="80" width="160" height="1" fill="#e67e22"/>
    <!-- 1. 递归子问题 -->
    <!-- 特殊格 -->
    <rect x="0" y="0" width="40" height="40" fill="#e74c3c" stroke="#c0392b" stroke-width="2"/>
    <text x="20" y="24" text-anchor="middle" font-size="7" fill="white" font-weight="700">★</text>
    <!-- 中心L -->
    <rect x="80" y="60" width="40" height="20" fill="#aed6f1" stroke="#2980b9" stroke-width="1.5"/>
    <rect x="100" y="80" width="20" height="40" fill="#aed6f1" stroke="#2980b9" stroke-width="1.5"/>
    <text x="110" y="86" text-anchor="middle" font-size="7" fill="#2980b9">L1</text>
    <!-- 递归填充各象限 用文字示意 -->
    <text x="20" y="60" font-size="8" fill="#27ae60">① 递归</text>
    <text x="120" y="60" font-size="8" fill="#27ae60">② 递归</text>
    <text x="120" y="140" font-size="8" fill="#27ae60">③ 递归</text>
    <text x="20" y="140" font-size="8" fill="#27ae60">④ 递归</text>
  </g>
</svg>

<!-- 终止条件 -->
<svg width="620" height="200" viewBox="0 0 620 200" style="display:block;margin:8px auto;">
  <text x="80" y="22" text-anchor="middle" font-size="12" font-weight="700" fill="#555">递归出口：k=1（2×2 棋盘，①有特殊格）</text>
  <text x="420" y="22" text-anchor="middle" font-size="12" font-weight="700" fill="#555">最终结果：全部填满</text>

  <g transform="translate(0,32)">
    <!-- 2x2 有★ -->
    <rect x="0" y="0" width="80" height="80" fill="none" stroke="#2c3e50" stroke-width="2"/>
    <line x1="0" y1="40" x2="80" y2="40" stroke="#bdc3c7" stroke-width="1"/>
    <line x1="40" y1="0" x2="40" y2="80" stroke="#bdc3c7" stroke-width="1"/>
    <rect x="0" y="0" width="40" height="40" fill="#e74c3c" stroke="#c0392b" stroke-width="2"/>
    <text x="20" y="24" text-anchor="middle" font-size="8" fill="white" font-weight="700">★</text>
    <!-- L骨牌覆盖剩余3格 -->
    <rect x="40" y="0" width="40" height="40" fill="#d2b4de" stroke="#8e44ad" stroke-width="1.5"/>
    <rect x="40" y="40" width="40" height="40" fill="#d2b4de" stroke="#8e44ad" stroke-width="1.5"/>
    <rect x="0" y="40" width="40" height="40" fill="#d2b4de" stroke="#8e44ad" stroke-width="1.5"/>
    <text x="60" y="24" text-anchor="middle" font-size="8" fill="#8e44ad">L</text>
    <text x="60" y="64" text-anchor="middle" font-size="8" fill="#8e44ad">L</text>
    <text x="20" y="64" text-anchor="middle" font-size="8" fill="#8e44ad">L</text>

    <!-- 箭头 -->
    <line x1="110" y1="40" x2="150" y2="40" stroke="#e67e22" stroke-width="2" marker-end="url(#arrow)"/>
    <defs><marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#e67e22"/></marker></defs>
  </g>

  <g transform="translate(160,32)">
    <!-- 最终4x4完成状态 -->
    <rect x="0" y="0" width="160" height="160" fill="none" stroke="#2c3e50" stroke-width="2"/>
    <line x1="0" y1="40" x2="160" y2="40" stroke="#bdc3c7" stroke-width="1"/>
    <line x1="0" y1="80" x2="160" y2="80" stroke="#bdc3c7" stroke-width="1"/>
    <line x1="0" y1="120" x2="160" y2="120" stroke="#bdc3c7" stroke-width="1"/>
    <line x1="40" y1="0" x2="40" y2="160" stroke="#bdc3c7" stroke-width="1"/>
    <line x1="80" y1="0" x2="80" y2="160" stroke="#bdc3c7" stroke-width="1"/>
    <line x1="120" y1="0" x2="120" y2="160" stroke="#bdc3c7" stroke-width="1"/>
    <!-- ★ -->
    <rect x="0" y="0" width="40" height="40" fill="#e74c3c" stroke="#c0392b" stroke-width="2"/>
    <text x="20" y="24" text-anchor="middle" font-size="9" fill="white" font-weight="700">★</text>
    <!-- 象限①填充 -->
    <rect x="40" y="0" width="40" height="40" fill="#d2b4de" stroke="#8e44ad" stroke-width="1"/>
    <rect x="0" y="40" width="40" height="40" fill="#d2b4de" stroke="#8e44ad" stroke-width="1"/>
    <rect x="40" y="40" width="40" height="40" fill="#d2b4de" stroke="#8e44ad" stroke-width="1"/>
    <!-- 象限②填充 -->
    <rect x="80" y="0" width="40" height="40" fill="#f9e79f" stroke="#f1c40f" stroke-width="1"/>
    <rect x="80" y="40" width="40" height="40" fill="#f9e79f" stroke="#f1c40f" stroke-width="1"/>
    <rect x="120" y="0" width="40" height="40" fill="#f9e79f" stroke="#f1c40f" stroke-width="1"/>
    <!-- 中心L -->
    <rect x="80" y="60" width="40" height="20" fill="#aed6f1" stroke="#2980b9" stroke-width="1"/>
    <rect x="100" y="80" width="20" height="40" fill="#aed6f1" stroke="#2980b9" stroke-width="1"/>
    <!-- 象限③填充 -->
    <rect x="80" y="120" width="40" height="40" fill="#f5b7b1" stroke="#c0392b" stroke-width="1"/>
    <rect x="120" y="80" width="40" height="40" fill="#f5b7b1" stroke="#c0392b" stroke-width="1"/>
    <rect x="120" y="120" width="40" height="40" fill="#f5b7b1" stroke="#c0392b" stroke-width="1"/>
    <!-- 象限④填充 -->
    <rect x="0" y="80" width="40" height="40" fill="#a9dfbf" stroke="#1e8449" stroke-width="1"/>
    <rect x="0" y="120" width="40" height="40" fill="#a9dfbf" stroke="#1e8449" stroke-width="1"/>
    <rect x="40" y="120" width="40" height="40" fill="#a9dfbf" stroke="#1e8449" stroke-width="1"/>
    <!-- 图例 -->
    <rect x="0" y="168" width="12" height="12" fill="#d2b4de"/>
    <text x="16" y="179" font-size="8" fill="#555">①</text>
    <rect x="40" y="168" width="12" height="12" fill="#f9e79f"/>
    <text x="56" y="179" font-size="8" fill="#555">②</text>
    <rect x="80" y="168" width="12" height="12" fill="#aed6f1"/>
    <text x="96" y="179" font-size="8" fill="#555">中心L</text>
    <rect x="140" y="168" width="12" height="12" fill="#f5b7b1"/>
    <text x="156" y="179" font-size="8" fill="#555">③</text>
    <rect x="180" y="168" width="12" height="12" fill="#a9dfbf"/>
    <text x="196" y="179" font-size="8" fill="#555">④</text>
  </g>
</svg>

<h2>三、分治正确性关键</h2>

<div class="rule-box">
<strong>为什么中心放 L 骨牌后四个子问题等价？</strong><br><br>
每个 2×2 子棋盘原本有 4 格，我们的 L 骨牌覆盖了<strong>不含特殊格的三个子棋盘</strong>的"内角"各一格。这样每个子棋盘都变成了"有一个特殊格的 2×2 棋盘"——与原始问题<strong>完全同构</strong>。递归直到 k=1（2²）时直接放骨牌，问题解决。
</div>

<h2>四、复杂度分析</h2>

<div class="complexity">
<strong>递推式</strong>：T(k) = 4T(k-1) + O(1)，其中 n = 2<sup>k</sup><br>
<strong>求解</strong>：T(k) = O(4<sup>k</sup>) = <strong style="font-size:14pt;color:#c0392b;">O(n²)</strong><br>
<strong>含义</strong>：棋盘有 n² 格，每格恰好被覆盖一次（特殊格除外），骨牌数为 (n²-1)/3<br>
<strong>这是最优的</strong>——必须填满所有格子，至少 O(n²) 下界
</div>

<h2>五、C++ 代码</h2>

<pre style="background:#f8f9fa;padding:10pt;border:1px solid #ddd;border-radius:4pt;font-size:9.5pt;line-height:1.5;overflow-x:auto;font-family:Consolas,'Courier New',monospace;">
int board[1025][1025];   // 棋盘
int tile = 1;             // 骨牌编号

// tr,tc = 子棋盘左上角坐标, dr,dc = 特殊格坐标, size = 边长
void chessboard(int tr, int tc, int dr, int dc, int size) {
    if (size == 1) return;              // 1×1 无需覆盖

    int t = tile++;                     // 当前骨牌编号
    int s = size / 2;                   // 拆成 4 个 half

    // ① 左上象限
    if (dr < tr + s && dc < tc + s)
        chessboard(tr, tc, dr, dc, s);  // 特殊格在这个象限，递归
    else {
        board[tr+s-1][tc+s-1] = t;      // 放右下角做"人造特殊格"
        chessboard(tr, tc, tr+s-1, tc+s-1, s);
    }

    // ② 右上象限
    if (dr < tr + s && dc >= tc + s)
        chessboard(tr, tc+s, dr, dc, s);
    else {
        board[tr+s-1][tc+s] = t;        // 放左下角
        chessboard(tr, tc+s, tr+s-1, tc+s, s);
    }

    // ③ 左下象限
    if (dr >= tr + s && dc < tc + s)
        chessboard(tr+s, tc, dr, dc, s);
    else {
        board[tr+s][tc+s-1] = t;        // 放右上角
        chessboard(tr+s, tc, tr+s, tc+s-1, s);
    }

    // ④ 右下象限
    if (dr >= tr + s && dc >= tc + s)
        chessboard(tr+s, tc+s, dr, dc, s);
    else {
        board[tr+s][tc+s] = t;          // 放左上角
        chessboard(tr+s, tc+s, tr+s, tc+s, s);
    }
}</pre>

<p style="font-size:9.5pt;color:#888;margin-top:14pt;text-align:center;">
棋盘覆盖 · 分治法经典应用 · 骨牌数 = (4<sup>k</sup> - 1) / 3
</p>

</body>
</html>"""

async def main():
    out_dir = r"D:\Agent工作区\Claude Code工作区\Course\算法课\期末复习资料\学习笔记"
    os.makedirs(out_dir, exist_ok=True)
    html_path = os.path.join(out_dir, "棋盘覆盖问题.html")
    pdf_path = os.path.join(out_dir, "棋盘覆盖问题.pdf")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(HTML)
    print(f"HTML → {html_path}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(f"file:///{os.path.abspath(html_path)}")
        await page.pdf(path=pdf_path, format="A4", print_background=True,
                       margin={"top": "18mm", "bottom": "18mm", "left": "16mm", "right": "16mm"})
        await browser.close()
    print(f"PDF → {pdf_path}")
    print("完成！")

if __name__ == "__main__":
    asyncio.run(main())
