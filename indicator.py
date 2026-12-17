'''
ネットワークデータの各種指標を計算する
入力: 第1引数 ネットワークデータ名(.gt形式),
      第2引数 次数分布の軸スケール(x, yの順に0で線形, 1で対数, 省略時は"00")
出力: ノード数N, 総リンク数M, 平均次数<k>, 最小次数k_min, 最大次数k_max,
      平均経路長L, 直径D, 次数分布P(k)(matplotlib, 元のファイル名-degree.png にも保存)
'''

import graph_tool.all as gt
import numpy as np
import matplotlib.pyplot as plt
import os
import sys

# 軸スケールの設定(重い計算を始める前に確認する)
scale = sys.argv[2] if len(sys.argv) > 2 else "00"
if scale not in ("00", "01", "10", "11"):
    print(f"$ python3 {sys.argv[0]} [hoge.gt] [00|01|10|11 (plot mode)]")
    sys.exit(1)

try:
    g = gt.load_graph(sys.argv[1])
    base, _ = os.path.splitext(sys.argv[1])    # 拡張子を除いた入力ファイル名

    N = g.num_vertices()
    M = g.num_edges()

    # 次数関連
    deg = g.get_total_degrees(g.get_vertices())
    k_ave = float(np.mean(deg))      # 無向ネットワークでは 2M/N と一致する
    k_min = int(np.min(deg))
    k_max = int(np.max(deg))
    count = np.bincount(deg)         # インデックスkの要素が次数kのノード数
    k_list = np.nonzero(count)[0]    # ノードが1つ以上存在するkのみ残す
    Pk = count[k_list] / N

    # 最短経路長(全ノードペアの最短経路長の分布をC++側でまとめて計算する)
    # L と D は連結なネットワークでのみ意味を持つ指標
    _, hist = gt.label_components(g)
    if len(hist) > 1:
        print(f"warning: このネットワークには複数の連結成分が存在します")
        print("         L と D は到達可能なノードのペアのみで計算します")
    counts, bins = gt.distance_histogram(g)    # counts[i] は最短経路長が bins[i] のノードペアの数
    dist = bins[:-1]
    n_pairs = counts.sum()                     # 到達可能なノードペアの数(自分自身との組は含まない)
    if n_pairs > 0:
        L_ave = float(np.sum(counts * dist) / n_pairs)
        D = int(np.max(dist[counts > 0]))
    else:
        print("warning: 到達可能なノードのペアが存在しないため, L と D は計算できません")
        L_ave = None
        D = None

    # 各指標を出力
    print(f"N:\t{N}")
    print(f"M:\t{M}")
    print(f"<k>:\t{k_ave:.4f}")
    print(f"k_min:\t{k_min}")
    print(f"k_max:\t{k_max}")
    print(f"L:\t{L_ave:.4f}" if L_ave is not None else "L:\t-")
    print(f"D:\t{D}" if D is not None else "D:\t-")

    # 次数分布を描画
    if scale[0] == "1" and k_list[0] == 0:    # 対数軸では次数0を描画できない
        print("warning: 次数 0 のノードは対数軸では描画できないため除外します")
        k_list = k_list[1:]
        Pk = Pk[1:]
    plt.rcParams["font.size"] = 14
    plt.figure(figsize = (7, 7))
    plt.plot(k_list, Pk, marker = "o", linestyle = "-")
    plt.xscale("log" if scale[0] == "1" else "linear")
    plt.yscale("log" if scale[1] == "1" else "linear")
    plt.xlabel("$k$")
    plt.ylabel("$P(k)$")
    plt.grid(True)
    plt.tight_layout()    # 軸ラベルが切れないように余白を調整
    plt.savefig(f"{base}-degree.png")
    print(f"\n次数分布を保存しました ({base}-degree.png)")
    plt.show()

except Exception as e:
    print(e)
    print(f"$ python3 {sys.argv[0]} [hoge.gt] [00|01|10|11 (plot mode)]")
