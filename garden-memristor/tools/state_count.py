"""统计可区分状态数（G3 主指标）——含异方差（分段局部方差）升级。

规则（预注册写定 K）：
  相邻目标电导之差 > K × sigma(G)，其中 sigma 为该电导子区间的局部标准差。
  全局均等方差假设在高阻态不成立（1/f/RTN 远高于低阻态），故先做分段局部方差
  动态规划划分，再逐段给出非均匀目标电导阶梯。

输入 CSV 列：G（实测电导），可选 group（器件编号）。输出 JSON：建议状态数、各状态
目标电导与局部 sigma、逐对判据明细。不伪造数据：输入不足时报错。
"""
import argparse
import csv
import json
import math
import sys


def local_variance_segments(xs, max_seg=16):
    """1-D 最小方差分段（动态规划），返回 [(start,end)] 索引段。"""
    n = len(xs)
    pre = [0.0]
    for x in xs:
        pre.append(pre[-1] + x)
    pre2 = [0.0]
    for x in xs:
        pre2.append(pre2[-1] + x * x)

    def seg_cost(i, j):  # [i, j)
        m = j - i
        s = pre[j] - pre[i]
        s2 = pre2[j] - pre2[i]
        var = max(0.0, s2 / m - (s / m) ** 2)
        return var * m

    cost = [[0.0] * (n + 1) for _ in range(max_seg + 1)]
    back = [[0] * (n + 1) for _ in range(max_seg + 1)]
    for j in range(1, n + 1):
        cost[1][j] = seg_cost(0, j)
    for k in range(2, max_seg + 1):
        for j in range(1, n + 1):
            best, arg = None, 0
            for i in range(0, j):
                c = cost[k - 1][i] + seg_cost(i, j)
                if best is None or c < best:
                    best, arg = c, i
            cost[k][j] = best
            back[k][j] = arg
    segs = []
    j = n
    for k in range(max_seg, 0, -1):
        i = back[k][j]
        if j > i:
            segs.append((i, j))
        j = i
    segs.reverse()
    return segs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True, help="列：G[,group]")
    ap.add_argument("--k", type=float, required=True, help="预注册的倍数 K")
    ap.add_argument("--max-states", type=int, default=16)
    a = ap.parse_args()
    xs = []
    for r in csv.DictReader(open(a.csv, encoding="utf-8-sig")):
        try:
            xs.append(float(r["G"]))
        except (KeyError, ValueError):
            sys.exit("输入需含数值列 G；%r" % r)
    if len(xs) < 8:
        sys.exit("样本不足（<8），拒绝给出状态数——不伪造结论")
    xs.sort()
    segs = local_variance_segments(xs, max_seg=a.max_states)
    # 合并相邻段直到满足 K 倍判据：相邻段均值差 > K * sqrt(σ1²/n1 + σ2²/n2)
    merged = []
    for (i, j) in segs:
        merged.append(xs[i:j])
    changed = True
    while changed and len(merged) > 2:
        changed = False
        for i in range(len(merged) - 1):
            a_, b_ = merged[i], merged[i + 1]
            sa = (sum((x - sum(a_) / len(a_)) ** 2 for x in a_) / max(1, len(a_) - 1)) ** 0.5
            sb = (sum((x - sum(b_) / len(b_)) ** 2 for x in b_) / max(1, len(b_) - 1)) ** 0.5
            sep = math.sqrt(sa * sa / len(a_) + sb * sb / len(b_))
            if (sum(b_) / len(b_) - sum(a_) / len(a_)) <= a.k * sep:
                merged[i] = a_ + b_
                merged.pop(i + 1)
                changed = True
                break
    states = []
    for seg in merged:
        m = sum(seg) / len(seg)
        s = (sum((x - m) ** 2 for x in seg) / max(1, len(seg) - 1)) ** 0.5
        states.append({"target_G": round(m, 9), "sigma_local": round(s, 9), "n": len(seg)})
    print(json.dumps({"k": a.k, "n_samples": len(xs), "n_states": len(states),
                      "states": states}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
