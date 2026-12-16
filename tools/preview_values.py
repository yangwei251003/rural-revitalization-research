"""Derive the accessible preview and CSV from one synthetic summary."""
from hashlib import sha256
from pathlib import Path
from html import escape
import json, csv, io

def write_values(summary, out: Path):
    if summary["identity"] != "SYNTHETIC DEMO — NOT OBSERVED DATA" or summary["seed"] != 20261026:
        raise ValueError("Expected the fixed-seed synthetic preview")
    series = [
        ("年度均值", [(str(r["year"]), format(r["score"], ".6f")) for r in summary["meanTrend"]]),
        ("熵权（%）", [(r["code"], format(r["percent"], ".4f")) for r in summary["weights"]]),
    ]
    if [len(rows) for _, rows in series] != [8,14]:
        raise ValueError("Incomplete preview")
    text = io.StringIO()
    writer = csv.writer(text,lineterminator="\n")
    writer.writerow(["数据身份","种子","序列","年份或指标","值"])
    tables = []
    for title,rows in series:
        cells = []
        for key,value in rows:
            writer.writerow(["合成演示，非观测数据",summary["seed"],title,key,value])
            cells.append(f'<tr><th scope="row">{escape(key)}</th><td>{value}</td></tr>')
        tables.append(f'<table><caption>{title}</caption><tbody>{"".join(cells)}</tbody></table>')
    data = text.getvalue().encode("utf-8-sig")
    (out/"synthetic.csv").write_bytes(data)
    digest = sha256(data).hexdigest()
    return ('<h2>图中数值 · 合成数据</h2><p>固定种子 20261026，非观测数据。仅用于核对程序输出。</p>'
            '<p><a download href="synthetic.csv">下载 22 行合成数据 CSV</a></p>'
            f'<p style="overflow-wrap:anywhere">CSV SHA-256 · <code>{digest}</code></p>'
            '<div class="values">' + "".join(tables) + "</div>")
