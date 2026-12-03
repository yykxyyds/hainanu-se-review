#!/usr/bin/env python3
"""0-1背包回溯法笔记"""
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
.box-gold { background: #fef9e7; border: 1px solid #f9e79f; border-radius: 6pt; padding: 8pt 14pt; margin: 8pt 0; text-align: center; }
.box-pink { background: #fdedec; border: 1px solid #f5b7b1; border-radius: 6pt; padding: 8pt 14pt; margin: 8pt 0; }
table { width: 100%; border-collapse: collapse; margin: 8pt 0; font-size: 10.5pt; }
th { background: #1a5276; color: white; padding: 6pt 10pt; text-align: center; }
td { border: 1px solid #d5dbdb; padding: 5pt 10pt; }
tr:nth-child(even) { background: #f8f9fa; }
pre.code { background: #f8f9fa; padding: 8pt; border: 1px solid #ddd; border-radius: 4pt; font-size: 9.5pt; line-height: 1.5; font-family: Consolas,'Courier New',monospace; }
.tag { display: inline-block; background: #d4efdf; color: #1e8449; padding: 0 6pt; border-radius: 3pt; font-weight: 700; font-size: 10pt; }
</style>
</head>
<body>

<h1>0-1 背包问题 · 回溯法</h1>
<p style="text-align:center;color:#888;font-size:10pt;">时间复杂度 O(n2ⁿ) 详解</p>

<h2>一、问题回顾</h2>
<p>n 个物品，每个有重量 w[i] 和价值 v[i]，背包容量 C。<strong>每个物品要么拿要么不拿（不能拆）</strong>，求总价值最大。</p>

<div class="box">
<strong>示例：</strong> n=3, C=10<br>
物品 1：w=5, v=20 &nbsp;|&nbsp; 物品 2：w=4, v=15 &nbsp;|&nbsp; 物品 3：w=3, v=10<br>
最优解：选物品 1+2 = 35（重量 9 ≤ 10）
</div>

<h2>二、解空间树（子集树）</h2>

<p>每个物品有两种选择：<strong>选（1）</strong>或<strong>不选（0）</strong>。n=3 时的解空间树：</p>

<svg width="620" height="260" viewBox="0 0 620 260" style="display:block;margin:6px auto;">
  <!-- 根 -->
  <circle cx="310" cy="20" r="18" fill="#eaf2f8" stroke="#2c3e50" stroke-width="1.5"/>
  <text x="310" y="26" text-anchor="middle" font-size="10" font-weight="700">根</text>

  <!-- 第1层 -->
  <line x1="310" y1="38" x2="200" y2="80" stroke="#2c3e50" stroke-width="1.2"/>
  <text x="240" y="62" font-size="9" fill="#27ae60">选1</text>
  <line x1="310" y1="38" x2="420" y2="80" stroke="#bdc3c7" stroke-width="1.2" stroke-dasharray="5,3"/>
  <text x="370" y="62" font-size="9" fill="#e74c3c">不选1</text>

  <circle cx="200" cy="95" r="18" fill="#d4efdf" stroke="#27ae60" stroke-width="1.5"/>
  <text x="200" y="101" text-anchor="middle" font-size="10" font-weight="700" fill="#27ae60">1</text>
  <circle cx="420" cy="95" r="18" fill="#f2f3f4" stroke="#bdc3c7" stroke-width="1.5"/>
  <text x="420" y="101" text-anchor="middle" font-size="10" fill="#bdc3c7">0</text>

  <!-- 第2层 从 选1 -->
  <line x1="200" y1="113" x2="110" y2="155" stroke="#2c3e50" stroke-width="1.2"/>
  <text x="138" y="140" font-size="9" fill="#27ae60">选2</text>
  <line x1="200" y1="113" x2="290" y2="155" stroke="#bdc3c7" stroke-width="1.2" stroke-dasharray="5,3"/>
  <text x="240" y="140" font-size="9" fill="#e74c3c">不选2</text>

  <circle cx="110" cy="170" r="18" fill="#d4efdf" stroke="#27ae60" stroke-width="1.5"/>
  <text x="110" y="176" text-anchor="middle" font-size="10" font-weight="700" fill="#27ae60">1</text>
  <circle cx="290" cy="170" r="18" fill="#f2f3f4" stroke="#bdc3c7" stroke-width="1.5"/>
  <text x="290" y="176" text-anchor="middle" font-size="10" fill="#bdc3c7">0</text>

  <!-- 第2层 从 不选1 -->
  <line x1="420" y1="113" x2="340" y2="155" stroke="#2c3e50" stroke-width="1.2"/>
  <text x="370" y="140" font-size="9" fill="#27ae60">选2</text>
  <line x1="420" y1="113" x2="510" y2="155" stroke="#bdc3c7" stroke-width="1.2" stroke-dasharray="5,3"/>
  <text x="470" y="140" font-size="9" fill="#e74c3c">不选2</text>

  <circle cx="340" cy="170" r="18" fill="#d4efdf" stroke="#27ae60" stroke-width="1.5"/>
  <text x="340" y="176" text-anchor="middle" font-size="10" font-weight="700" fill="#27ae60">1</text>
  <circle cx="510" cy="170" r="18" fill="#f2f3f4" stroke="#bdc3c7" stroke-width="1.5"/>
  <text x="510" y="176" text-anchor="middle" font-size="10" fill="#bdc3c7">0</text>

  <!-- 第3层 从 选1选2 -->
  <line x1="110" y1="188" x2="60" y2="228" stroke="#2c3e50" stroke-width="1.2"/>
  <line x1="110" y1="188" x2="160" y2="228" stroke="#bdc3c7" stroke-width="1.2" stroke-dasharray="5,3"/>
  <text x="80" y="215" font-size="8" fill="#27ae60">选3</text>
  <text x="140" y="215" font-size="8" fill="#e74c3c">不选3</text>
  <circle cx="60" cy="242" r="15" fill="#d4efdf" stroke="#27ae60" stroke-width="1.2"/>
  <circle cx="160" cy="242" r="15" fill="#f2f3f4" stroke="#bdc3c7" stroke-width="1.2"/>

  <!-- 第3层 从 选1不选2 -->
  <line x1="290" y1="188" x2="240" y2="228" stroke="#2c3e50" stroke-width="1.2"/>
  <line x1="290" y1="188" x2="340" y2="228" stroke="#bdc3c7" stroke-width="1.2" stroke-dasharray="5,3"/>
  <circle cx="240" cy="242" r="15" fill="#d4efdf" stroke="#27ae60" stroke-width="1.2"/>
  <circle cx="340" cy="242" r="15" fill="#f2f3f4" stroke="#bdc3c7" stroke-width="1.2"/>

  <!-- 第3层 从 不选1选2 -->
  <line x1="340" y1="188" x2="390" y2="228" stroke="#2c3e50" stroke-width="1.2"/>
  <line x1="510" y1="188" x2="460" y2="228" stroke="#bdc3c7" stroke-width="1.2" stroke-dasharray="5,3"/>
  <line x1="510" y1="188" x2="560" y2="228" stroke="#bdc3c7" stroke-width="1.2" stroke-dasharray="5,3"/>
  <circle cx="390" cy="242" r="15" fill="#d4efdf" stroke="#27ae60" stroke-width="1.2"/>
  <circle cx="460" cy="242" r="15" fill="#f2f3f4" stroke="#bdc3c7" stroke-width="1.2"/>
  <circle cx="560" cy="242" r="15" fill="#f2f3f4" stroke="#bdc3c7" stroke-width="1.2"/>
</svg>

<p><strong>子集树</strong>：每个结点分两支（选/不选），共 <strong>2ⁿ 个叶子</strong>，总结点数 ≈ 2ⁿ⁺¹ - 1。</p>

<h2>三、回溯法代码</h2>

<pre class="code">
int bestv = 0;      // 当前最优价值
int cv = 0, cw = 0;  // 当前价值、当前重量

void backtrack(int i) {
    if (i > n) {                      // 到叶子：更新最优解
        bestv = max(bestv, cv);
        return;
    }

    // 左分支：选物品 i
    if (cw + w[i] <= C) {             // 约束：不超重
        x[i] = 1;
        cw += w[i];  cv += v[i];
        backtrack(i + 1);
        cw -= w[i];  cv -= v[i];      // 回溯恢复
    }

    // 右分支：不选物品 i
    if (bound(i) > bestv) {           // 限界：上界 > 当前最优才搜
        x[i] = 0;
        backtrack(i + 1);
    }
}</pre>

<h2>四、为什么是 O(n2ⁿ)？</h2>

<h3>两个因素叠加</h3>

<table>
<tr><th>因素</th><th>量级</th><th>说明</th></tr>
<tr>
  <td><strong>子集树结点数</strong></td>
  <td style="text-align:center;font-size:13pt;color:#c0392b;"><strong>O(2ⁿ)</strong></td>
  <td>n 层满二叉树，总结点数 2ⁿ⁺¹-1 ≈ 2ⁿ</td>
</tr>
<tr>
  <td><strong>bound() 耗时</strong></td>
  <td style="text-align:center;font-size:13pt;color:#c0392b;"><strong>O(n)</strong></td>
  <td>每次调用需遍历剩余物品算上界</td>
</tr>
<tr style="background:#fef9e7;">
  <td><strong>总复杂度</strong></td>
  <td style="text-align:center;font-size:15pt;color:#c0392b;font-weight:700;">O(2ⁿ) × O(n) <br>= <u>O(n2ⁿ)</u></td>
  <td>每个结点 × 每个结点的操作</td>
</tr>
</table>

<h3>bound() 为什么是 O(n)？</h3>
<p>bound(i) 要估算"从当前状态出发最多还能拿多少价值"：</p>
<pre class="code">
int bound(int i) {
    int left = C - cw;                // 剩余容量
    int val = cv;                     // 当前价值
    // 把剩下的物品按单位价值排序后尽量装
    while (i <= n && w[i] <= left) {  // 遍历剩余物品 O(n)
        left -= w[i];
        val += v[i];
        i++;
    }
    // 最后一个装一部分（分数背包的松弛）
    if (i <= n) val += v[i] * left / w[i];
    return val;
}</pre>

<p><strong>剩余物品最多 n 个</strong>，所以 bound() 是 <strong>O(n)</strong>。</p>

<h3>那选项 C（O(2ⁿ)）为什么不对？</h3>

<div class="box-pink">
<strong>C、O(2ⁿ)</strong> 只是子集树的<strong>叶子结点数</strong>，但回溯法在每个结点上还做了 <strong>bound() 计算</strong>。<br>
O(2ⁿ) 只算了"去了多少个结点"，没算"每个结点花了多少时间"。<br><br>
就像去超市买东西：<strong>O(2ⁿ)</strong> 是逛了 2ⁿ 家店，<strong>O(n2ⁿ)</strong> 是每家店还要花 n 分钟挑东西。
</div>

<h2>五、复杂度对比</h2>

<table>
<tr><th>算法</th><th>时间复杂度</th><th>特点</th></tr>
<tr><td>回溯法</td><td style="text-align:center;font-weight:700;">O(n2ⁿ)</td><td>暴力搜索 + 剪枝，最坏还是指数级</td></tr>
<tr><td>动态规划</td><td style="text-align:center;font-weight:700;">O(nC)</td><td>伪多项式（C 大时也会很慢）</td></tr>
<tr><td>贪心法</td><td style="text-align:center;font-weight:700;">O(n log n)</td><td><span style="color:#c0392b;">不能保证最优解</span></td></tr>
</table>

<div class="box-gold">
<strong>一句话：</strong><br>
回溯法遍历 <strong>O(2ⁿ)</strong> 个结点，每个结点调用 bound() 花 <strong>O(n)</strong>，<br>
所以 <span style="font-size:14pt;color:#c0392b;font-weight:700;">总复杂度 = O(n2ⁿ)</span>
</div>

<hr style="margin:18pt 0;border:none;border-top:1px solid #ddd;">
<p style="text-align:center;font-size:9pt;color:#aaa;">0-1背包问题 · 回溯法时间复杂度解析</p>
</body>
</html>"""

async def main():
    d = r"D:\Agent工作区\Claude Code工作区\Course\算法课\期末复习资料\学习笔记"
    os.makedirs(d, exist_ok=True)
    h = os.path.join(d, "0-1背包回溯法.html")
    p = os.path.join(d, "0-1背包回溯法.pdf")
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
