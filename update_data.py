# -*- coding: utf-8 -*-
"""更新双色球/大乐透近100期开奖数据，重新生成 data.js"""
import json, os, ssl, urllib.request

DIR = os.path.dirname(os.path.abspath(__file__))
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

def fetch(url, referer):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Referer": referer,
    })
    with urllib.request.urlopen(req, timeout=60, context=CTX) as r:
        return json.loads(r.read().decode("utf-8"))

def main():
    # 双色球（中国福彩官方接口）
    ssq_raw = fetch(
        "https://www.cwl.gov.cn/cwl_admin/front/cwlkj/search/kjxx/findDrawNotice?name=ssq&pageNo=1&pageSize=100&systemType=PC",
        "https://www.cwl.gov.cn/")["result"]
    ssq = [{"code": r["code"], "date": r["date"][:10],
            "red": [int(x) for x in r["red"].split(",")],
            "blue": [int(r["blue"])]} for r in ssq_raw]

    # 大乐透（体彩官方接口）
    dlt_raw = fetch(
        "https://webapi.sporttery.cn/gateway/lottery/getHistoryPageListV1.qry?gameNo=85&provinceId=0&pageSize=100&isVerify=1&pageNo=1",
        "https://www.lottery.gov.cn/")["value"]["list"]
    dlt = []
    for r in dlt_raw:
        nums = r["lotteryDrawResult"].split()
        dlt.append({"code": r["lotteryDrawNum"], "date": r["lotteryDrawTime"],
                    "front": [int(x) for x in nums[:5]],
                    "back": [int(x) for x in nums[5:]]})

    out = os.path.join(DIR, "data.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("const SSQ_DATA = " + json.dumps(ssq, ensure_ascii=False) + ";\n")
        f.write("const DLT_DATA = " + json.dumps(dlt, ensure_ascii=False) + ";\n")

    print("=" * 48)
    print(f" 双色球  已更新 {len(ssq)} 期，最新：第 {ssq[0]['code']} 期（{ssq[0]['date']}）")
    print(f" 大乐透  已更新 {len(dlt)} 期，最新：第 {dlt[0]['code']} 期（{dlt[0]['date']}）")
    print(f" 数据文件：{out}")
    print(" 刷新浏览器页面即可看到新数据")
    print("=" * 48)

if __name__ == "__main__":
    main()
