#!/usr/bin/env python3
"""最优装载问题笔记"""
import sys, os, asyncio
sys.stdout.reconfigure(encoding='utf-8')
from playwright.async_api import async_playwright

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
@page { margin: 18mm 16mm; }
body { font-family: "Microsoft YaHei","PingFang SC",sans-serif; font-size: 11pt; line-height: 1.8; color: #1a1a1a; max-width: 780px; margin: 0 auto; }
h1 { font-size: 20pt; color: #1a5276; text-align: center; border-bottom: 3px solid #1a5276; padding-bottom: 8pt; }
h2 { font-size: 15pt; color: #1a5276; margin-top: 20pt; padding-left: 6pt; border-left: 4px solid #1a5276; }
h3 { font-size: 12pt; color: #2c3e50; margin-top: 14pt; }
.box { background: #eaf2f8; border: 1px solid #aed6f1; border-radius: 6pt; padding: 8pt 14pt; margin: 8pt 0; }
.box strong { color: #1a5276; }
.box-gold { background: #fef9e7; border: 1px solid #f9e79f; border-radius: 6pt; padding: 8pt 14pt; margin: 8pt 0; }
.box-pink { background: #fdedec; border: 1px solid #f5b7b1; border-radius: 6pt; padding: 8pt 14pt; margin: 8pt 0; }
table { width: 100%; border-collapse: collapse; margin: 8pt 0; font-size: 10.5pt; }
th { background: #1a5276; color: white; padding: 6pt 10pt; text-align: center; }
td { border: 1px solid #d5dbdb; padding: 5pt 10pt; }
tr:nth-child(even) { background: #f8f9fa; }
pre.code { background: #f8f9fa; padding: 8pt; border: 1px solid #ddd; border-radius: 4pt; font-size: 9.5pt; line-height: 1.5; font-family: Consolas,'Courier New',monospace; }
.tag { display: inline-block; padding: 1pt 8pt; border-radius: 3pt; font-weight: 700; font-size: 10pt; }
.tag-ok { background: #d4efdf; color: #1e8449; }
.tag-fail { background: #fadbd8; color: #922b21; }
</style>
</head>
<body>

<h1>最优装载问题 · 贪心算法</h1>
<p style="text-align:center;color:#888;font-size:10pt;">O(n log n) · 与 0-1 背包的对比</p>

<h2>一、问题定义</h2>

<div class="box">
<strong>输入</strong>：n 个集装箱，重量 w[1..n]，船载重上限 C<br>
<strong>目标</strong>：在不超过 C 的前提下，装<strong>尽可能多的集装箱</strong>（个数最多）<br>
<strong>约束</strong>：每个集装箱要么装要么不装，<strong>不能拆</strong><br><br>
<span style="font-size:10pt;color:#888;">📌 所有集装箱没有"价值"区别，装 1 个就是 1 个</span>
</div>

<h2>二、贪心策略</h2>

<div class="box-gold" style="text-align:center;font-size:12pt;">
<strong>按重量从小到大排序，依次装最轻的</strong><br>
<span style="font-size:10pt;color:#888;">直到下一个装不下了为止</span>
</div>

<h3>例子：C=50</h3>

<svg width="620" height="200" viewBox="0 0 620 200" style="display:block;margin:6px auto;">
  <!-- 排序前 -->
  <text x="100" y="22" text-anchor="middle" font-size="11" font-weight="700" fill="#555">排序前</text>
  <rect x="10" y="32" width="40" height="40" rx="4" fill="#f5b7b1" stroke="#c0392b" stroke-width="1.5"/>
  <text x="30" y="56" text-anchor="middle" font-size="9" fill="#c0392b">10t</text>
  <rect x="55" y="32" width="40" height="40" rx="4" fill="#aed6f1" stroke="#2980b9" stroke-width="1.5"/>
  <text x="75" y="56" text-anchor="middle" font-size="9" fill="#2980b9">8t</text>
  <rect x="100" y="32" width="40" height="40" rx="4" fill="#f9e79f" stroke="#f1c40f" stroke-width="1.5"/>
  <text x="120" y="56" text-anchor="middle" font-size="9" fill="#7d6608">20t</text>
  <rect x="145" y="32" width="40" height="40" rx="4" fill="#d2b4de" stroke="#8e44ad" stroke-width="1.5"/>
  <text x="165" y="56" text-anchor="middle" font-size="9" fill="#8e44ad">15t</text>
  <rect x="190" y="32" width="40" height="40" rx="4" fill="#a9dfbf" stroke="#1e8449" stroke-width="1.5"/>
  <text x="210" y="56" text-anchor="middle" font-size="9" fill="#1e8449">5t</text>
  <rect x="235" y="32" width="40" height="40" rx="4" fill="#f0b27a" stroke="#ca6f1e" stroke-width="1.5"/>
  <text x="255" y="56" text-anchor="middle" font-size="9" fill="#ca6f1e">12t</text>

  <!-- 箭头 -->
  <line x1="160" y1="80" x2="160" y2="100" stroke="#e67e22" stroke-width="2" marker-end="url(#a)"/>
  <defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M 0 0 L 10 5 L 0 10 z" fill="#e67e22"/></marker></defs>
  <text x="178" y="94" font-size="9" fill="#e67e22">排序 ↓</text>

  <!-- 排序后 -->
  <text x="100" y="118" text-anchor="middle" font-size="11" font-weight="700" fill="#555">排序后（按重量升序）</text>
  <rect x="10" y="128" width="40" height="40" rx="4" fill="#a9dfbf" stroke="#1e8449" stroke-width="1.5"/>
  <text x="30" y="152" text-anchor="middle" font-size="9" fill="#1e8449">5t ✓</text>
  <rect x="55" y="128" width="40" height="40" rx="4" fill="#aed6f1" stroke="#2980b9" stroke-width="1.5"/>
  <text x="75" y="152" text-anchor="middle" font-size="9" fill="#2980b9">8t ✓</text>
  <rect x="100" y="128" width="40" height="40" rx="4" fill="#f5b7b1" stroke="#c0392b" stroke-width="1.5"/>
  <text x="120" y="152" text-anchor="middle" font-size="9" fill="#c0392b">10t ✓</text>
  <rect x="145" y="128" width="40" height="40" rx="4" fill="#f0b27a" stroke="#ca6f1e" stroke-width="1.5"/>
  <text x="165" y="152" text-anchor="middle" font-size="9" fill="#ca6f1e">12t ✓</text>
  <rect x="190" y="128" width="40" height="40" rx="4" fill="#d2b4de" stroke="#8e44ad" stroke-width="1.5"/>
  <text x="210" y="152" text-anchor="middle" font-size="9" fill="#8e44ad">15t ✓</text>
  <rect x="235" y="128" width="40" height="40" rx="4" fill="#f2f3f4" stroke="#bdc3c7" stroke-width="1.5"/>
  <text x="255" y="152" text-anchor="middle" font-size="9" fill="#bdc3c7">20t ⛔</text>

  <!-- 船 -->
  <path d="M 10 185 L 300 185 L 280 195 L 15 195 Z" fill="#d5dbdb" stroke="#2c3e50" stroke-width="1"/>
  <text x="155" y="178" text-anchor="middle" font-size="8" fill="#555">剩余容量 0，装了 5 个</text>
</svg>

<h3>为什么不先装重的？</h3>

<table>
<tr><th>策略</th><th>装法</th><th>结果</th></tr>
<tr>
  <td><strong>最轻优先</strong></td>
  <td>5 + 8 + 10 + 12 + 15 = 50</td>
  <td><span class="tag tag-ok">✅ 装了 5 个</span></td>
</tr>
<tr>
  <td><strong>最重优先</strong></td>
  <td>20 + 15 = 35，装不下 12</td>
  <td><span class="tag tag-fail">❌ 只装了 2 个</span></td>
</tr>
</table>

<p>所有集装箱价值相同（都是 1 个），装轻的不占空间，同样的载重能装更多。</p>

<h2>三、复杂度</h2>

<div class="box-gold" style="text-align:center;">
<strong>主要计算量在于排序：O(n log n)</strong><br>
<span style="font-size:10pt;color:#888;">排序 O(n log n) + 装的过程 O(n) = O(n log n)</span>
</div>

<p>第 53 题考的就是这一点：</p>
<div class="box-pink">
<strong>53. 采用贪心算法的最优装载问题的主要计算量在于将集装箱依其重量从小到大排序，故算法的时间复杂度为 (　)。</strong><br>
A、O(n2ⁿ)　　B、O(n log n)　　C、O(2ⁿ)　　D、O(n)<br>
<span style="color:#27ae60;font-weight:700;">答案：B</span>
</div>

<h2>四、代码</h2>

<pre class="code">
void Loading(int x[], Type w[], Type c, int n) {
    int *t = new int[n + 1];
    Sort(w, t, n);          // 按重量排序，t 记录排序后的下标顺序
    for (int i = 1; i <= n; i++) x[i] = 0;

    for (int i = 1; i <= n && w[t[i]] <= c; i++) {
        x[t[i]] = 1;        // 装这个集装箱
        c -= w[t[i]];       // 剩余容量减少
    }
}</pre>

<h2>五、与 0-1 背包的对比</h2>

<table>
<tr><th></th><th>最优装载</th><th>0-1 背包</th></tr>
<tr>
  <td><strong>目标</strong></td>
  <td>装的数量<strong>最多</strong></td>
  <td>装的价值<strong>最大</strong></td>
</tr>
<tr>
  <td><strong>每个物品</strong></td>
  <td>价值都是 1（没有区别）</td>
  <td>价值各不相同</td>
</tr>
<tr>
  <td><strong>贪心是否最优</strong></td>
  <td><span class="tag tag-ok">✅ 是</span></td>
  <td><span class="tag tag-fail">❌ 否</span></td>
</tr>
<tr>
  <td><strong>贪心策略</strong></td>
  <td>装最轻的</td>
  <td>按单位价值装（不保证最优）</td>
</tr>
<tr>
  <td><strong>主要计算量</strong></td>
  <td>排序 O(n log n)</td>
  <td>回溯 O(n2ⁿ) 或 DP O(nC)</td>
</tr>
</table>

<h2>六、一句话</h2>

<div class="box" style="text-align:center;font-size:12pt;">
<strong>最优装载 = 所有物品价值都是 1 的 0-1 背包</strong><br>
<span style="font-size:10pt;color:#888;">价值都一样，装轻的划算，所以贪心有效</span>
</div>

<hr style="margin:18pt 0;border:none;border-top:1px solid #ddd;">
<p style="text-align:center;font-size:9pt;color:#aaa;">最优装载问题 · 贪心算法笔记</p>
</body>
</html>"""

async def main():
    d = r"D:\Agent工作区\Claude Code工作区\Course\算法课\期末复习资料\学习笔记"
    os.makedirs(d, exist_ok=True)
    h = os.path.join(d, "最优装载问题.html")
    p = os.path.join(d, "最优装载问题.pdf")
    with open(h, "w", encoding="utf-8") as f: f.write(HTML)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        pg = await b.new_page()
        await pg.goto(f"file:///{os.path.abspath(h)}")
        await pg.pdf(path=p, format="A4", print_background=True,
                     margin={"top":"18mm","bottom":"18mm","left":"16mm","right":"16mm"})
        await b.close()
    print(f"PDF → {p}")
    from pypdf import PdfReader
    r = PdfReader(p); print(f"页数: {len(r.pages)}")

if __name__ == "__main__":
    asyncio.run(main())
