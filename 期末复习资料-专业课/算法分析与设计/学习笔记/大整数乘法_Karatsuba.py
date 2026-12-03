#!/usr/bin/env python3
"""大整数乘法（Karatsuba）笔记"""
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
h2 { font-size: 15pt; color: #1a5276; margin-top: 22pt; padding-left: 6pt; border-left: 4px solid #1a5276; }
h3 { font-size: 12pt; color: #2c3e50; margin-top: 14pt; }
.box { background: #eaf2f8; border: 1px solid #aed6f1; border-radius: 6pt; padding: 8pt 14pt; margin: 8pt 0; }
.box strong { color: #1a5276; }
.box-gold { background: #fef9e7; border: 1px solid #f9e79f; border-radius: 6pt; padding: 8pt 14pt; margin: 8pt 0; }
.comp { width: 100%; border-collapse: collapse; margin: 8pt 0; font-size: 10.5pt; }
.comp th { background: #1a5276; color: white; padding: 6pt 10pt; text-align: center; }
.comp td { border: 1px solid #d5dbdb; padding: 5pt 10pt; vertical-align: top; }
.comp tr:nth-child(even) { background: #f8f9fa; }
.ok { color: #27ae60; font-weight: 700; }
.no { color: #c0392b; font-weight: 700; }
.magic { background: #fef9e7; color: #935116; font-weight: 700; }
.tag { display: inline-block; background: #d4efdf; color: #1e8449; padding: 0 6pt; border-radius: 3pt; font-weight: 700; font-size: 10pt; }
pre.code { background: #f8f9fa; padding: 8pt; border: 1px solid #ddd; border-radius: 4pt; font-size: 9.5pt; line-height: 1.5; font-family: Consolas,'Courier New',monospace; }
.complexity-box { text-align: center; background: #fef9e7; border: 1px solid #f9e79f; border-radius: 6pt; padding: 10pt; margin: 10pt 0; font-size: 11pt; }
</style>
</head>
<body>

<h1>大整数乘法 · Karatsuba 算法</h1>
<p style="text-align:center;color:#888;font-size:10pt;">分治策略优化版 · 复杂度 O(n<sup>1.585</sup>)</p>

<h2>一、问题</h2>
<p>两个 n 位的大整数相乘。普通竖式乘法：</p>
<pre style="background:#f8f9fa;padding:6pt 12pt;font-size:12pt;font-family:monospace;">
    1 2 3 4
  × 5 6 7 8
  ---------
    9 8 7 2    ← 每位乘每位，4×4=16 次个位乘法
  8 6 3 8
  7 4 0 4
  6 1 7 0
  ---------
  7 0 0 6 6 5 2
</pre>
<p>n 位数 → 需要 <strong>n² 次</strong>个位乘法，即 <strong>O(n²)</strong>。位数大了就很慢。</p>

<h2>二、分治思路</h2>

<h3>拆数</h3>
<p>把两个 n 位数各拆成两半：</p>
<div class="box">
<strong>X = a × 10<sup>n/2</sup> + b</strong>　　高位 a，低位 b<br>
<strong>Y = c × 10<sup>n/2</sup> + d</strong>　　高位 c，低位 d<br><br>
<span style="font-size:10pt;color:#888;">如 1234 → a=12（高两位），b=34（低两位）</span>
</div>

<p>展开乘法得到 <strong>4 项</strong>：</p>
<div class="box-gold" style="text-align:center;font-size:13pt;">
X × Y = <span style="color:#c0392b;">① a×c</span> × 10<sup>n</sup> + <span style="color:#2980b9;">(② a×d + ③ b×c)</span> × 10<sup>n/2</sup> + <span style="color:#27ae60;">④ b×d</span>
</div>

<h2>三、两种做法对比</h2>
<p>以 <strong>1234 × 5678</strong> 为例（拆成 a=12, b=34, c=56, d=78）：</p>

<table class="comp">
<tr><th style="width:18%;">步骤</th><th style="width:41%;">普通分治（4 次乘法）</th><th style="width:41%;">🎯 Karatsuba（3 次乘法）</th></tr>
<tr>
  <td><strong>① a×c</strong><br><span style="font-size:9pt;color:#888;">高位×高位</span></td>
  <td>12 × 56 = <strong>672</strong>　<span class="ok">✓ 真算</span></td>
  <td>12 × 56 = <strong>672</strong>　<span class="ok">✓ 真算</span></td>
</tr>
<tr>
  <td><strong>④ b×d</strong><br><span style="font-size:9pt;color:#888;">低位×低位</span></td>
  <td>34 × 78 = <strong>2652</strong>　<span class="ok">✓ 真算</span></td>
  <td>34 × 78 = <strong>2652</strong>　<span class="ok">✓ 真算</span></td>
</tr>
<tr>
  <td><strong>② a×d</strong><br><span style="font-size:9pt;color:#888;">高×低</span></td>
  <td>12 × 78 = <strong>936</strong>　<span class="ok">✓ 真算</span></td>
  <td rowspan="2" class="magic" style="text-align:center;background:#fef9e7;font-weight:700;">
  ✗ 不真算！<br><br>
  用⑤-①-④ 蹭出来：<br>
  <span style="font-size:13pt;">②+③ = 2840</span>
  </td>
</tr>
<tr>
  <td><strong>③ b×c</strong><br><span style="font-size:9pt;color:#888;">低×高</span></td>
  <td>34 × 56 = <strong>1904</strong>　<span class="ok">✓ 真算</span></td>
</tr>
<tr>
  <td><strong>⑤ (a+b)×(c+d)</strong><br><span style="font-size:9pt;color:#888;">和×和</span></td>
  <td style="color:#bbb;">不用算</td>
  <td>46 × 134 = <strong>6164</strong>　<span class="ok">✓ 真算（替代②③）</span></td>
</tr>
<tr style="background:#eaf2f8;">
  <td><strong>结果</strong></td>
  <td>
    ①×10000 + (②+③)×100 + ④<br>
    = 6720000 + <strong>2840</strong>00 + 2652<br>
    = <strong>7,006,652</strong>
  </td>
  <td>
    ①×10000 + (②+③)×100 + ④<br>
    = 6720000 + <strong>2840</strong>00 + 2652<br>
    = <strong>7,006,652</strong>　<span class="ok">✓</span>
  </td>
</tr>
</table>

<h2>四、Karatsuba 的核心技巧</h2>

<div class="box-gold">
<strong>为什么②+③不用真算？</strong><br><br>
⑤ = (a+b) × (c+d) = a×c + a×d + b×c + b×d = <strong>① + ② + ③ + ④</strong><br><br>
所以：<span style="font-size:13pt;color:#c0392b;font-weight:700;">② + ③ = ⑤ - ① - ④</span><br><br>
用<strong>两次减法</strong>代替<strong>一次乘法</strong>——减法的代价远小于乘法，所以赚了！
</div>

<h2>五、复杂度分析</h2>

<div class="complexity-box">
<strong>递推式：T(n) = 3T(n/2) + O(n)</strong><br>
主定理（log₂3 ≈ 1.585）：<br>
<span style="font-size:16pt;color:#c0392b;font-weight:700;">O(n<sup>1.585</sup>)　≈　O(n<sup>log₂3</sup>)</span>
</div>

<table class="comp">
<tr><th>n（位数）</th><th>普通竖式 O(n²)</th><th>Karatsuba O(n<sup>1.585</sup>)</th><th>节省比例</th></tr>
<tr><td>10</td><td>100</td><td>~39</td><td>61%</td></tr>
<tr><td>100</td><td>10,000</td><td>~2,511</td><td><strong>75%</strong></td></tr>
<tr><td>1,000</td><td>1,000,000</td><td>~63,096</td><td><strong>94%</strong></td></tr>
<tr><td>1,000,000</td><td>万亿级</td><td>约 3 亿</td><td>接近 99.99%</td></tr>
</table>

<p>位数越大，优势越明显。</p>

<h2>六、与分治法的关系</h2>

<div class="box">
<strong>Karatsuba 就是分治法，只是多了一个优化技巧</strong>

| 分治三要素 | Karatsuba 对应 |
|---|---|
| ① 分解 | 将 n 位拆成两个 n/2 位（a,b 和 c,d） |
| ② 求解 | 递归计算 a×c、b×d、(a+b)×(c+d) —— 3 次而非 4 次 |
| ③ 合并 | 加减与移位组合出最终结果 |
</div>

<p>普通分治在"求解"那一步算 4 次，Karatsuba 只算 3 次——<strong>省了 1/4 的工作量</strong>。每层递归都省，累积效果显著。</p>

<h2>七、一句话</h2>

<div class="box-gold" style="text-align:center;font-size:12pt;">
<strong>Karatsuba = 分治 + 一个小聪明</strong><br>
<span style="font-size:10pt;color:#888;">本来算 4 次小乘法，现在算 3 次，第 4 次用减法蹭出来</span>
</div>

<hr style="margin:18pt 0;border:none;border-top:1px solid #ddd;">
<p style="text-align:center;font-size:9pt;color:#aaa;">大整数乘法（Karatsuba）· 算法设计与分析笔记</p>
</body>
</html>"""

async def main():
    d = r"D:\Agent工作区\Claude Code工作区\Course\算法课\期末复习资料\学习笔记"
    os.makedirs(d, exist_ok=True)
    h = os.path.join(d, "大整数乘法_Karatsuba.html")
    p = os.path.join(d, "大整数乘法_Karatsuba.pdf")
    with open(h, "w", encoding="utf-8") as f:
        f.write(HTML)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        pg = await b.new_page()
        await pg.goto(f"file:///{os.path.abspath(h)}")
        await pg.pdf(path=p, format="A4", print_background=True,
                     margin={"top": "18mm","bottom": "18mm","left":"16mm","right":"16mm"})
        await b.close()
    print(f"PDF → {p}")
    from pypdf import PdfReader
    r = PdfReader(p)
    print(f"页数: {len(r.pages)}")

if __name__ == "__main__":
    asyncio.run(main())
