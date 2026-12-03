#!/usr/bin/env python3
"""生成分支限界法笔记：最大团(最大堆) vs TSP(最小堆)"""
import sys, os, asyncio
sys.stdout.reconfigure(encoding='utf-8')
from playwright.async_api import async_playwright

HTML_CONTENT = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
@page { margin: 18mm 16mm; }
body {
  font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
  font-size: 11pt;
  line-height: 1.7;
  color: #1a1a1a;
  max-width: 800px;
  margin: 0 auto;
}
h1 {
  font-size: 20pt; color: #1a5276; text-align: center;
  border-bottom: 3px solid #1a5276; padding-bottom: 8pt;
}
h2 {
  font-size: 14pt; color: #1a5276;
  margin-top: 20pt; padding-left: 6pt;
  border-left: 4px solid #1a5276;
}
h3 { font-size: 12pt; color: #2c3e50; margin-top: 14pt; }
.rule-box {
  background: #eaf2f8; border: 1px solid #aed6f1; border-radius: 6pt;
  padding: 10pt 14pt; margin: 10pt 0; font-size: 11pt;
}
.rule-box strong { color: #1a5276; }
.comparison-table {
  width: 100%; border-collapse: collapse; margin: 10pt 0;
}
.comparison-table th {
  background: #1a5276; color: white; padding: 6pt 10pt;
  text-align: center; font-size: 10.5pt;
}
.comparison-table td {
  border: 1px solid #d5dbdb; padding: 6pt 10pt; font-size: 10.5pt;
}
.comparison-table tr:nth-child(even) { background: #f8f9fa; }
.tag { display: inline-block; padding: 1pt 8pt; border-radius: 4pt; font-weight: 700; font-size: 10pt; }
.tag-max { background: #fdebd0; color: #935116; }
.tag-min { background: #d4efdf; color: #1e8449; }
</style>
</head>
<body>

<h1>分支限界法 · 活结点表组织方式</h1>

<h2>一、最大团问题 → 最大堆</h2>

<h3>什么是最大团</h3>
<p>无向图中，<strong>团（Clique）</strong> = 顶点子集内任意两点之间都有边。</p>
<p><strong>最大团</strong> = 顶点数最多的团。</p>

<svg width="540" height="180" viewBox="0 0 540 180" style="display:block;margin:8px auto;">
  <!-- 图 a: 普通图 -->
  <text x="20" y="22" font-size="11" fill="#555">图a：带边标注的图</text>
  <!-- 顶点 -->
  <circle cx="80" cy="100" r="22" fill="#eaf2f8" stroke="#2c3e50" stroke-width="2"/>
  <text x="80" y="106" text-anchor="middle" font-size="13" font-weight="700" fill="#2c3e50">1</text>
  <circle cx="200" cy="60" r="22" fill="#eaf2f8" stroke="#2c3e50" stroke-width="2"/>
  <text x="200" y="66" text-anchor="middle" font-size="13" font-weight="700" fill="#2c3e50">2</text>
  <circle cx="200" cy="140" r="22" fill="#eaf2f8" stroke="#2c3e50" stroke-width="2"/>
  <text x="200" y="146" text-anchor="middle" font-size="13" font-weight="700" fill="#2c3e50">3</text>
  <circle cx="320" cy="100" r="22" fill="#eaf2f8" stroke="#2c3e50" stroke-width="2"/>
  <text x="320" y="106" text-anchor="middle" font-size="13" font-weight="700" fill="#2c3e50">4</text>
  <!-- 边 -->
  <line x1="102" y1="100" x2="178" y2="60" stroke="#2c3e50" stroke-width="1.5"/>
  <line x1="102" y1="100" x2="178" y2="140" stroke="#2c3e50" stroke-width="1.5"/>
  <line x1="200" y1="82" x2="200" y2="118" stroke="#2c3e50" stroke-width="1.5"/>
  <line x1="222" y1="60" x2="298" y2="100" stroke="#2c3e50" stroke-width="1.5"/>
  <line x1="222" y1="140" x2="298" y2="100" stroke="#2c3e50" stroke-width="1.5"/>
  <line x1="200" y1="60" x2="320" y2="100" stroke="#d5dbdb" stroke-width="1.5" stroke-dasharray="6,4"/>
  <!-- 无 1-4 边，画 X -->
  <line x1="80" y1="100" x2="320" y2="100" stroke="#e74c3c" stroke-width="1.5" stroke-dasharray="4,4"/>
  <text x="200" y="44" text-anchor="middle" font-size="10" fill="#888" font-style="italic">(2,4)无边</text>

  <!-- 图 b: 最大团高亮 -->
  <text x="370" y="22" font-size="11" fill="#555">图b：最大团 {1,2,3}</text>
  <circle cx="420" cy="100" r="22" fill="#fdebd0" stroke="#e67e22" stroke-width="2.5"/>
  <text x="420" y="106" text-anchor="middle" font-size="13" font-weight="700" fill="#e67e22">1</text>
  <circle cx="490" cy="50" r="22" fill="#fdebd0" stroke="#e67e22" stroke-width="2.5"/>
  <text x="490" y="56" text-anchor="middle" font-size="13" font-weight="700" fill="#e67e22">2</text>
  <circle cx="490" cy="150" r="22" fill="#fdebd0" stroke="#e67e22" stroke-width="2.5"/>
  <text x="490" y="156" text-anchor="middle" font-size="13" font-weight="700" fill="#e67e22">3</text>
  <line x1="442" y1="100" x2="468" y2="50" stroke="#e67e22" stroke-width="2.5"/>
  <line x1="442" y1="100" x2="468" y2="150" stroke="#e67e22" stroke-width="2.5"/>
  <line x1="490" y1="72" x2="490" y2="128" stroke="#e67e22" stroke-width="2.5"/>
  <!-- 4 标灰 -->
  <circle cx="530" cy="100" r="22" fill="#f2f3f4" stroke="#bdc3c7" stroke-width="1.5"/>
  <text x="530" y="106" text-anchor="middle" font-size="13" fill="#bdc3c7">4</text>
  <text x="490" y="178" text-anchor="middle" font-size="10" fill="#e67e22">⛧ 两两相连</text>
</svg>

<h3>上界函数与搜索树</h3>
<p>当前选了 <strong>cn</strong> 个顶点（部分团），还剩 <strong>n-i</strong> 个待处理：</p>
<div class="rule-box">
<strong>上界 bound = cn + (n - i + 1)</strong><br>
<span style="font-size:10pt;color:#888;">含义：即使剩下所有顶点都能加入团，团的大小最多就是 cn + 剩余顶点数</span>
</div>

<svg width="700" height="380" viewBox="0 0 700 380" style="display:block;margin:8px auto;">
  <text x="16" y="22" font-size="11" fill="#555">搜索树（n=4 的最大团问题）：结点上的数字 = bound = cn + (n-i+1)</text>

  <!-- 根: i=1, cn=0 -->
  <circle cx="350" cy="50" r="26" fill="#fdebd0" stroke="#e67e22" stroke-width="2"/>
  <text x="350" y="46" text-anchor="middle" font-size="12" font-weight="700" fill="#e67e22">根</text>
  <text x="350" y="62" text-anchor="middle" font-size="11" fill="#e67e22">bound=4</text>

  <!-- 第1层：选1 / 不选1 -->
  <line x1="350" y1="76" x2="200" y2="140" stroke="#2c3e50" stroke-width="1.2"/>
  <text x="265" y="110" font-size="9" fill="#27ae60">选 1</text>
  <line x1="350" y1="76" x2="500" y2="140" stroke="#bdc3c7" stroke-width="1.2" stroke-dasharray="5,3"/>
  <text x="415" y="110" font-size="9" fill="#e74c3c">不选 1</text>

  <!-- 选1: i=2, cn=1 -->
  <circle cx="200" cy="165" r="26" fill="#d4efdf" stroke="#27ae60" stroke-width="2"/>
  <text x="200" y="161" text-anchor="middle" font-size="12" font-weight="700" fill="#27ae60">①</text>
  <text x="200" y="177" text-anchor="middle" font-size="11" fill="#27ae60">b=4</text>
  <!-- 不选1: i=2, cn=0 -->
  <circle cx="500" cy="165" r="26" fill="#f2f3f4" stroke="#bdc3c7" stroke-width="1.5"/>
  <text x="500" y="161" text-anchor="middle" font-size="12" fill="#bdc3c7">×①</text>
  <text x="500" y="177" text-anchor="middle" font-size="11" fill="#bdc3c7">b=3</text>

  <!-- 选1→选2 / 不选2 -->
  <line x1="200" y1="191" x2="90" y2="255" stroke="#2c3e50" stroke-width="1.2"/>
  <text x="135" y="228" font-size="9" fill="#27ae60">选 2</text>
  <line x1="200" y1="191" x2="310" y2="255" stroke="#bdc3c7" stroke-width="1.2" stroke-dasharray="5,3"/>
  <text x="240" y="228" font-size="9" fill="#e74c3c">不选 2</text>

  <!-- 选1选2: i=3, cn=2 -->
  <circle cx="90" cy="280" r="26" fill="#d4efdf" stroke="#27ae60" stroke-width="2"/>
  <text x="90" y="276" text-anchor="middle" font-size="12" font-weight="700" fill="#27ae60">②</text>
  <text x="90" y="292" text-anchor="middle" font-size="11" fill="#27ae60">b=4</text>
  <!-- 选1不选2: i=3, cn=1 -->
  <circle cx="310" cy="280" r="26" fill="#f5b7b1" stroke="#e74c3c" stroke-width="1.5"/>
  <text x="310" y="276" text-anchor="middle" font-size="12" fill="#e74c3c">×②</text>
  <text x="310" y="292" text-anchor="middle" font-size="11" fill="#e74c3c">b=3</text>

  <!-- 选1选2→选3 / 不选3 -->
  <line x1="90" y1="306" x2="90" y2="355" stroke="#2c3e50" stroke-width="1.2"/>
  <text x="106" y="335" font-size="9" fill="#27ae60">选 3 ✓</text>
</svg>

<h3>为什么用最大堆</h3>
<p>最大堆的堆顶始终是 <strong>上界最大的结点</strong>。在最大团问题中，上界越大意味着越有希望形成更大的团，因此优先扩展上界最大的结点，可以<strong>更快逼近最优解</strong>。</p>
<div class="rule-box">
<strong>核心逻辑：求最大值 → 上界越大越优 → 最大堆（每次取最大上界）</strong>
</div>

<h2>二、对比：TSP（旅行售货员问题）→ 最小堆</h2>

<h3>TSP 的上界函数</h3>
<p>TSP 求<strong>最短</strong>哈密顿回路，使用最小耗费优先：</p>
<div class="rule-box">
<strong>下界 bound = 当前已走路径长度 + 剩余顶点的最小出边估值</strong><br>
<span style="font-size:10pt;color:#888;">含义：当前路径长度 + 剩余最少还需要的距离 = 这条路径至少还有多长</span>
</div>

<p>因为是求<strong>最小值</strong>，下界越小表示这条路径越短、越有希望。所以优先扩展<strong>下界最小的结点</strong>。</p>
<div class="rule-box">
<strong>核心逻辑：求最小值 → 下界越小越优 → 最小堆（每次取最小下界）</strong>
</div>

<svg width="620" height="160" viewBox="0 0 620 160" style="display:block;margin:8px auto;">
  <!-- TSP 图 -->
  <text x="10" y="22" font-size="11" fill="#555">TSP 例子：4个城市，边上的数字=距离</text>
  <circle cx="120" cy="100" r="22" fill="#eaf2f8" stroke="#2c3e50" stroke-width="2"/>
  <text x="120" y="106" text-anchor="middle" font-size="13" font-weight="700">A</text>
  <circle cx="250" cy="40" r="22" fill="#eaf2f8" stroke="#2c3e50" stroke-width="2"/>
  <text x="250" y="46" text-anchor="middle" font-size="13" font-weight="700">B</text>
  <circle cx="250" cy="160" r="22" fill="#eaf2f8" stroke="#2c3e50" stroke-width="2"/>
  <text x="250" y="166" text-anchor="middle" font-size="13" font-weight="700">C</text>
  <circle cx="380" cy="100" r="22" fill="#eaf2f8" stroke="#2c3e50" stroke-width="2"/>
  <text x="380" y="106" text-anchor="middle" font-size="13" font-weight="700">D</text>
  <!-- 边+权重 -->
  <line x1="142" y1="100" x2="228" y2="40" stroke="#2c3e50" stroke-width="1.5"/>
  <text x="178" y="64" text-anchor="middle" font-size="11" fill="#e67e22" font-weight="700">3</text>
  <line x1="142" y1="100" x2="228" y2="160" stroke="#2c3e50" stroke-width="1.5"/>
  <text x="178" y="142" text-anchor="middle" font-size="11" fill="#e67e22" font-weight="700">4</text>
  <line x1="272" y1="40" x2="358" y2="100" stroke="#2c3e50" stroke-width="1.5"/>
  <text x="320" y="64" text-anchor="middle" font-size="11" fill="#e67e22" font-weight="700">2</text>
  <line x1="272" y1="160" x2="358" y2="100" stroke="#2c3e50" stroke-width="1.5"/>
  <text x="320" y="142" text-anchor="middle" font-size="11" fill="#e67e22" font-weight="700">5</text>
  <line x1="250" y1="62" x2="250" y2="138" stroke="#2c3e50" stroke-width="1.5"/>
  <text x="265" y="104" text-anchor="middle" font-size="11" fill="#e67e22" font-weight="700">6</text>
  <line x1="120" y1="78" x2="120" y2="122" stroke="#d5dbdb" stroke-width="1" stroke-dasharray="4,3"/>
  <!-- A-C 无边 -->
  <line x1="120" y1="100" x2="250" y2="100" stroke="#e74c3c" stroke-width="1" stroke-dasharray="5,3"/>
  <text x="170" y="96" font-size="9" fill="#e74c3c">无直连</text>
</svg>

<table class="comparison-table">
<tr><th style="width:15%;"></th><th style="width:42%;">最大团问题</th><th style="width:43%;">TSP（旅行售货员）</th></tr>
<tr><td><strong>目标</strong></td><td>找最大团 → 求<strong>最大</strong>值</td><td>找最短回路 → 求<strong>最小</strong>值</td></tr>
<tr><td><strong>界函数</strong></td><td><span class="tag tag-max">上界（越大越优）</span><br>bound = cn + (n-i+1)</td><td><span class="tag tag-min">下界（越小越优）</span><br>bound = 已走路程 + 剩余最小出边估计</td></tr>
<tr><td><strong>扩展策略</strong></td><td>优先扩展<strong>上界最大</strong>的结点<br>→ 更有希望得到更大的团</td><td>优先扩展<strong>下界最小</strong>的结点<br>→ 更有希望得到更短的路径</td></tr>
<tr><td><strong>活结点表</strong></td><td><span class="tag tag-max" style="font-size:12pt;padding:3pt 12pt;">最大堆</span></td><td><span class="tag tag-min" style="font-size:12pt;padding:3pt 12pt;">最小堆</span></td></tr>
</table>

<h2>三、一句话总结</h2>

<div class="rule-box" style="background:#fef9e7;border-color:#f9e79f;font-size:12pt;text-align:center;">
<strong>求最大 → 上界越大越好 → 用最大堆</strong><br>
<strong>求最小 → 下界越小越好 → 用最小堆</strong>
</div>

<p style="font-size:9.5pt;color:#888;margin-top:18pt;text-align:center;">
核心区别：堆的类型由目标函数决定——扩展"最有希望的"结点，而"希望"的定义就是界函数的方向。
</p>

</body>
</html>"""

async def main():
    out_dir = r"D:\Agent工作区\Claude Code工作区\Course\算法课\期末复习资料\学习笔记"
    os.makedirs(out_dir, exist_ok=True)
    html_path = os.path.join(out_dir, "分支限界法_活结点表组织方式.html")
    pdf_path = os.path.join(out_dir, "分支限界法_活结点表组织方式.pdf")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(HTML_CONTENT)
    print(f"HTML → {html_path}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(f"file:///{os.path.abspath(html_path)}")
        await page.pdf(
            path=pdf_path,
            format="A4",
            print_background=True,
            margin={"top": "18mm", "bottom": "18mm", "left": "16mm", "right": "16mm"},
        )
        await browser.close()
    print(f"PDF → {pdf_path}")
    print("完成！")

if __name__ == "__main__":
    asyncio.run(main())
