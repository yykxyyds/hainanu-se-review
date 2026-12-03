#!/usr/bin/env python3
"""综合笔记：本次对话涉及的几个重点算法"""
import sys, os, asyncio
sys.stdout.reconfigure(encoding='utf-8')
from playwright.async_api import async_playwright

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
@page { margin: 18mm 16mm; }
body { font-family: "Microsoft YaHei","PingFang SC",sans-serif; font-size: 11pt; line-height: 1.7; color: #1a1a1a; max-width: 800px; margin: 0 auto; }
h1 { font-size: 20pt; color: #1a5276; text-align: center; border-bottom: 3px solid #1a5276; padding-bottom: 8pt; }
h2 { font-size: 15pt; color: #1a5276; margin-top: 22pt; padding-left: 6pt; border-left: 4px solid #1a5276; }
h3 { font-size: 12pt; color: #2c3e50; margin-top: 14pt; }
.rule-box { background: #eaf2f8; border: 1px solid #aed6f1; border-radius: 6pt; padding: 8pt 14pt; margin: 8pt 0; }
.rule-box strong { color: #1a5276; }
.tag { display: inline-block; padding: 1pt 8pt; border-radius: 3pt; font-weight: 700; font-size: 10pt; }
.tag-max { background: #fdebd0; color: #935116; }
.tag-min { background: #d4efdf; color: #1e8449; }
table.comp { width: 100%; border-collapse: collapse; margin: 8pt 0; font-size: 10.5pt; }
table.comp th { background: #1a5276; color: white; padding: 5pt 8pt; text-align: center; }
table.comp td { border: 1px solid #d5dbdb; padding: 5pt 8pt; }
table.comp tr:nth-child(even) { background: #f8f9fa; }
pre.code { background: #f8f9fa; padding: 8pt; border: 1px solid #ddd; border-radius: 4pt; font-size: 9pt; line-height: 1.5; overflow-x: auto; font-family: Consolas,'Courier New',monospace; }
</style>
</head>
<body>

<h1>算法重点难点 · 综合笔记</h1>
<p style="text-align:center;color:#888;font-size:10pt;">棋盘覆盖 / 分支限界堆选择 / 大整数乘法 / 概率算法辨析</p>

<!-- ==================== 棋盘覆盖 ==================== -->
<h2>一、棋盘覆盖问题（分治法）</h2>

<h3>问题定义</h3>
<p>2<sup>k</sup> × 2<sup>k</sup> 棋盘，恰好 <strong>1 个特殊格</strong>，用 L 型三格骨牌覆盖其余所有格子。</p>

<h3>L 型骨牌（4 种旋转形态）</h3>
<svg width="420" height="70" viewBox="0 0 420 70" style="display:block;margin:4px auto;">
  <rect x="20" y="10" width="18" height="18" fill="#f5b7b1" stroke="#c0392b" stroke-width="1.2"/>
  <rect x="38" y="10" width="18" height="18" fill="#f5b7b1" stroke="#c0392b" stroke-width="1.2"/>
  <rect x="20" y="28" width="18" height="18" fill="#f5b7b1" stroke="#c0392b" stroke-width="1.2"/>
  <text x="28" y="64" text-anchor="middle" font-size="9" fill="#555">└</text>
  <rect x="90" y="10" width="18" height="18" fill="#aed6f1" stroke="#2980b9" stroke-width="1.2"/>
  <rect x="90" y="28" width="18" height="18" fill="#aed6f1" stroke="#2980b9" stroke-width="1.2"/>
  <rect x="108" y="28" width="18" height="18" fill="#aed6f1" stroke="#2980b9" stroke-width="1.2"/>
  <text x="99" y="64" text-anchor="middle" font-size="9" fill="#555">┘</text>
  <rect x="160" y="10" width="18" height="18" fill="#f9e79f" stroke="#f1c40f" stroke-width="1.2"/>
  <rect x="160" y="28" width="18" height="18" fill="#f9e79f" stroke="#f1c40f" stroke-width="1.2"/>
  <rect x="142" y="10" width="18" height="18" fill="#f9e79f" stroke="#f1c40f" stroke-width="1.2"/>
  <text x="158" y="64" text-anchor="middle" font-size="9" fill="#555">┌</text>
  <rect x="240" y="28" width="18" height="18" fill="#d2b4de" stroke="#8e44ad" stroke-width="1.2"/>
  <rect x="222" y="10" width="18" height="18" fill="#d2b4de" stroke="#8e44ad" stroke-width="1.2"/>
  <rect x="240" y="10" width="18" height="18" fill="#d2b4de" stroke="#8e44ad" stroke-width="1.2"/>
  <text x="233" y="64" text-anchor="middle" font-size="9" fill="#555">┐</text>
</svg>

<h3>分治策略（k=2, 4×4 为例）</h3>
<p><strong>三步走</strong>：①分四块 → ②中心放 L（给无★的三块造★）→ ③递归</p>

<svg width="620" height="170" viewBox="0 0 620 170" style="display:block;margin:6px auto;">
  <text x="80" y="18" text-anchor="middle" font-size="10" font-weight="700" fill="#555">Step 1: 分四块</text>
  <text x="280" y="18" text-anchor="middle" font-size="10" font-weight="700" fill="#555">Step 2: 中心放L</text>
  <text x="510" y="18" text-anchor="middle" font-size="10" font-weight="700" fill="#555">Step 3: 递归填满</text>

  <!-- Step 1 -->
  <g transform="translate(0,26)">
    <rect x="0" y="0" width="120" height="120" fill="none" stroke="#2c3e50" stroke-width="1.5"/>
    <line x1="60" y1="0" x2="60" y2="120" stroke="#e67e22" stroke-width="2.5"/>
    <line x1="0" y1="60" x2="120" y2="60" stroke="#e67e22" stroke-width="2.5"/>
    <rect x="0" y="0" width="30" height="30" fill="#e74c3c" stroke="#c0392b" stroke-width="1.5"/>
    <text x="15" y="20" text-anchor="middle" font-size="8" fill="white" font-weight="700">★</text>
    <text x="22" y="40" font-size="7" fill="#888">有★</text>
    <text x="82" y="18" font-size="7" fill="#888">无★</text>
    <text x="82" y="100" font-size="7" fill="#888">无★</text>
    <text x="22" y="100" font-size="7" fill="#888">无★</text>
  </g>

  <line x1="140" y1="86" x2="170" y2="86" stroke="#888" stroke-width="1" marker-end="url(#a)"/>
  <defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M 0 0 L 10 5 L 0 10 z" fill="#888"/></marker></defs>

  <!-- Step 2 -->
  <g transform="translate(180,26)">
    <rect x="0" y="0" width="120" height="120" fill="none" stroke="#2c3e50" stroke-width="1.5"/>
    <line x1="60" y1="0" x2="60" y2="120" stroke="#e67e22" stroke-width="2.5"/>
    <line x1="0" y1="60" x2="120" y2="60" stroke="#e67e22" stroke-width="2.5"/>
    <rect x="0" y="0" width="30" height="30" fill="#e74c3c" stroke="#c0392b" stroke-width="1.5"/>
    <text x="15" y="20" text-anchor="middle" font-size="8" fill="white" font-weight="700">★</text>
    <!-- 中心L -->
    <rect x="60" y="45" width="30" height="15" fill="#aed6f1" stroke="#2980b9" stroke-width="1.2"/>
    <rect x="75" y="60" width="15" height="30" fill="#aed6f1" stroke="#2980b9" stroke-width="1.2"/>
    <text x="82" y="66" text-anchor="middle" font-size="7" fill="#2980b9">L</text>
  </g>

  <line x1="310" y1="86" x2="340" y2="86" stroke="#888" stroke-width="1" marker-end="url(#a)"/>

  <!-- Step 3 -->
  <g transform="translate(350,26)">
    <rect x="0" y="0" width="120" height="120" fill="none" stroke="#2c3e50" stroke-width="1.5"/>
    <line x1="60" y1="0" x2="60" y2="120" stroke="#e67e22" stroke-width="2.5"/>
    <line x1="0" y1="60" x2="120" y2="60" stroke="#e67e22" stroke-width="2.5"/>
    <rect x="0" y="0" width="30" height="30" fill="#e74c3c" stroke="#c0392b" stroke-width="1.5"/>
    <text x="15" y="20" text-anchor="middle" font-size="8" fill="white" font-weight="700">★</text>
    <!-- ① 填充 -->
    <rect x="30" y="0" width="30" height="30" fill="#d2b4de" stroke="#8e44ad" stroke-width="0.8"/>
    <rect x="0" y="30" width="30" height="30" fill="#d2b4de" stroke="#8e44ad" stroke-width="0.8"/>
    <rect x="30" y="30" width="30" height="30" fill="#d2b4de" stroke="#8e44ad" stroke-width="0.8"/>
    <!-- ② 填充 -->
    <rect x="60" y="0" width="30" height="30" fill="#f9e79f" stroke="#f1c40f" stroke-width="0.8"/>
    <rect x="90" y="0" width="30" height="30" fill="#f9e79f" stroke="#f1c40f" stroke-width="0.8"/>
    <rect x="60" y="30" width="30" height="30" fill="#f9e79f" stroke="#f1c40f" stroke-width="0.8"/>
    <!-- 中 L -->
    <rect x="60" y="45" width="30" height="15" fill="#aed6f1" stroke="#2980b9" stroke-width="1"/>
    <rect x="75" y="60" width="15" height="30" fill="#aed6f1" stroke="#2980b9" stroke-width="1"/>
    <!-- ③ -->
    <rect x="90" y="60" width="30" height="30" fill="#f5b7b1" stroke="#c0392b" stroke-width="0.8"/>
    <rect x="60" y="90" width="30" height="30" fill="#f5b7b1" stroke="#c0392b" stroke-width="0.8"/>
    <rect x="90" y="90" width="30" height="30" fill="#f5b7b1" stroke="#c0392b" stroke-width="0.8"/>
    <!-- ④ -->
    <rect x="0" y="60" width="30" height="30" fill="#a9dfbf" stroke="#1e8449" stroke-width="0.8"/>
    <rect x="0" y="90" width="30" height="30" fill="#a9dfbf" stroke="#1e8449" stroke-width="0.8"/>
    <rect x="30" y="90" width="30" height="30" fill="#a9dfbf" stroke="#1e8449" stroke-width="0.8"/>
  </g>
</svg>

<div class="rule-box">
<strong>分治关键</strong>：中心 L 骨牌覆盖三个无★象限的内角各一格，让每个子棋盘都有了"人造★"。<br>
<strong>递归出口</strong>：2×2 棋盘，已有★，剩余 3 格直接一个 L 覆盖。<br>
<strong>复杂度</strong>：T(k) = 4T(k-1) + O(1) → <strong>O(n²)</strong>（n = 2<sup>k</sup>）
</div>

<!-- ==================== 分支限界堆选择 ==================== -->
<h2>二、分支限界法 · 活结点表组织方式</h2>

<h3>核心规则</h3>
<div class="rule-box" style="background:#fef9e7;border-color:#f9e79f;font-size:12pt;text-align:center;">
<strong>求最大 → 上界越大越好 → 最大堆</strong><br>
<strong>求最小 → 下界越小越好 → 最小堆</strong>
</div>

<h3>最大团问题（求最大 → 最大堆）</h3>
<p><strong>团（Clique）</strong>：顶点子集中任意两点都有边相连的<strong>完全子图</strong>。<strong>最大团</strong> = 顶点最多的团。</p>
<p><strong>上界 bound = cn + (n - i + 1)</strong>（当前团大小 + 剩余顶点数）</p>
<svg width="420" height="120" viewBox="0 0 420 120" style="display:block;margin:4px auto;">
  <text x="12" y="18" font-size="10" fill="#555">图例</text>
  <circle cx="60" cy="60" r="18" fill="#fdebd0" stroke="#e67e22" stroke-width="2"/>
  <text x="60" y="66" text-anchor="middle" font-size="10" font-weight="700" fill="#e67e22">1</text>
  <circle cx="120" cy="30" r="18" fill="#fdebd0" stroke="#e67e22" stroke-width="2"/>
  <text x="120" y="36" text-anchor="middle" font-size="10" font-weight="700" fill="#e67e22">2</text>
  <circle cx="120" cy="90" r="18" fill="#fdebd0" stroke="#e67e22" stroke-width="2"/>
  <text x="120" y="96" text-anchor="middle" font-size="10" font-weight="700" fill="#e67e22">3</text>
  <circle cx="190" cy="60" r="18" fill="#f2f3f4" stroke="#bdc3c7" stroke-width="1.5"/>
  <text x="190" y="66" text-anchor="middle" font-size="10" fill="#bdc3c7">4</text>
  <line x1="78" y1="60" x2="102" y2="30" stroke="#e67e22" stroke-width="2"/>
  <line x1="78" y1="60" x2="102" y2="90" stroke="#e67e22" stroke-width="2"/>
  <line x1="120" y1="48" x2="120" y2="72" stroke="#e67e22" stroke-width="2"/>
  <text x="160" y="90" font-size="9" fill="#e67e22">最大团 {1,2,3}</text>
</svg>

<p style="font-size:10pt;color:#888;">搜索时，上界大的结点先扩展——因为上界大意味着可能形成更大的团。</p>

<h3>TSP（求最小 → 最小堆）</h3>
<p><strong>下界 bound = 已走路径 + 剩余最小出边估值</strong></p>
<p style="font-size:10pt;color:#888;">搜索时，下界小的结点先扩展——因为下界小意味着可能形成更短的路径。</p>

<table class="comp">
<tr><th></th><th>最大团问题</th><th>TSP（旅行售货员）</th></tr>
<tr><td><strong>目标</strong></td><td>找最大团 → 求<strong>最大</strong>值</td><td>找最短回路 → 求<strong>最小</strong>值</td></tr>
<tr><td><strong>界函数</strong></td><td><span class="tag tag-max">上界</span> bound = cn + (n-i+1)</td><td><span class="tag tag-min">下界</span> bound = 已走路程 + 剩余估计</td></tr>
<tr><td><strong>扩展策略</strong></td><td>优先扩展<strong>上界最大</strong>的结点</td><td>优先扩展<strong>下界最小</strong>的结点</td></tr>
<tr><td><strong>活结点表</strong></td><td><span class="tag tag-max" style="font-size:11pt;">最大堆</span></td><td><span class="tag tag-min" style="font-size:11pt;">最小堆</span></td></tr>
</table>

<!-- ==================== 大整数乘法 ==================== -->
<h2>三、大整数乘法（Karatsuba · 分治策略）</h2>

<h3>问题</h3>
<p>两个 n 位数相乘，普通竖式 O(n²)。</p>

<h3>普通分治 vs Karatsuba 对比</h3>
<p>以 <strong>1234 × 5678</strong> 为例，拆成高两位和低两位：</p>

<table class="comp">
<tr><th>步骤</th><th style="width:38%;">普通分治（算 4 次）</th><th style="width:38%;">Karatsuba（算 3 次）</th></tr>
<tr>
  <td><strong>① 前×前</strong></td>
  <td>12 × 56 = <strong>672</strong>   ✓ 真算</td>
  <td>12 × 56 = <strong>672</strong>   ✓ 真算</td>
</tr>
<tr>
  <td><strong>② 前×后</strong></td>
  <td>12 × 78 = <strong>936</strong>   ✓ 真算</td>
  <td rowspan="2" style="background:#fef9e7;"><strong>不真算</strong><br>用⑤-①-④ 蹭出来：<br><span style="color:#c0392b;font-weight:700;">②+③ = 2840</span></td>
</tr>
<tr>
  <td><strong>③ 后×前</strong></td>
  <td>34 × 56 = <strong>1904</strong>  ✓ 真算</td>
</tr>
<tr>
  <td><strong>④ 后×后</strong></td>
  <td>34 × 78 = <strong>2652</strong>  ✓ 真算</td>
  <td>34 × 78 = <strong>2652</strong>  ✓ 真算</td>
</tr>
<tr>
  <td><strong>⑤ (前+后)×(前+后)</strong></td>
  <td style="color:#888;">不用算</td>
  <td>46 × 134 = <strong>6164</strong>  ✓ 真算（代替②③）</td>
</tr>
<tr style="background:#eaf2f8;">
  <td><strong>结果</strong></td>
  <td>6720000+284000+2652<br>= <strong>7006652</strong></td>
  <td>6720000+284000+2652<br>= <strong>7006652</strong> ✓</td>
</tr>
</table>

<div class="rule-box">
<strong>为什么②+③不用算？</strong><br>
⑤ = (a+b)×(c+d) = ac + ad + bc + bd = ① + ② + ③ + ④<br>
所以 <strong>② + ③ = ⑤ - ① - ④</strong>，用两个减法代替一次乘法。<br><br>
<strong>复杂度</strong>：T(n) = 3T(n/2) + O(n) → <strong>O(n<sup>1.585</sup>)</strong>，比 O(n²) 快很多。
</div>

<p><strong>它和分治法的关系</strong>：Karatsuba 完全符合分治三要素（分解→求解→合并），只是在"求解"这一步用技巧从 4 个子问题减到了 3 个，本质还是分治。</p>

<!-- ==================== 概率算法辨析 ==================== -->
<h2>四、概率算法 · 解的正确性辨析</h2>

<table class="comp">
<tr><th>算法</th><th>输出特性</th><th>解是否正确</th><th>典型例子</th></tr>
<tr>
  <td><strong>蒙特卡罗</strong></td>
  <td>总有输出</td>
  <td><strong>可能错误</strong>（可控制错误概率）</td>
  <td>素数检测（Miller-Rabin）</td>
</tr>
<tr>
  <td><strong>拉斯维加斯</strong></td>
  <td>成功→输出；失败→无输出</td>
  <td><span style="color:#27ae60;font-weight:700;">有输出则一定正确</span></td>
  <td>N 皇后随机回溯</td>
</tr>
<tr>
  <td><strong>舍伍德</strong></td>
  <td>总有输出</td>
  <td><span style="color:#27ae60;font-weight:700;">一定正确</span></td>
  <td>随机化快速排序</td>
</tr>
<tr>
  <td><strong>数值概率</strong></td>
  <td>总有输出</td>
  <td>数值近似，误差可控</td>
  <td>蒙特卡罗积分求 π</td>
</tr>
</table>

<p>第 39 题：<strong>"解未必正确的是（ ）"</strong> → 答案应为 <strong>A（蒙特卡罗算法）</strong>，因为它以一定概率输出错误解（如合数被误判为素数）。</p>
<p style="font-size:10pt;color:#888;">教材答案版写的 B（拉斯维加斯）可能有误——拉斯维加斯的核心特性就是"绝不输出错误解"。</p>

<hr style="margin:20pt 0;border:none;border-top:1px solid #ddd;">
<p style="text-align:center;font-size:9pt;color:#aaa;">算法设计与分析 · 重点难点笔记</p>

</body>
</html>"""

async def main():
    d = r"D:\Agent工作区\Claude Code工作区\Course\算法课\期末复习资料\学习笔记"
    os.makedirs(d, exist_ok=True)
    for path in (os.path.join(d, "重点算法综合笔记.html"), os.path.join(d, "重点算法综合笔记.pdf")):
        pass
    h = os.path.join(d, "重点算法综合笔记.html")
    p = os.path.join(d, "重点算法综合笔记.pdf")
    with open(h, "w", encoding="utf-8") as f: f.write(HTML)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        pg = await b.new_page()
        await pg.goto(f"file:///{os.path.abspath(h)}")
        await pg.pdf(path=p, format="A4", print_background=True, margin={"top": "18mm","bottom": "18mm","left":"16mm","right":"16mm"})
        await b.close()
    print(f"PDF → {p}")
    from pypdf import PdfReader
    r = PdfReader(p)
    print(f"页数: {len(r.pages)}")

if __name__ == "__main__":
    asyncio.run(main())
