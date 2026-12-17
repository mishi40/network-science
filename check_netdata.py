import graph_tool.all as gt
import os
import sys

try:
    # ネットワーク(.gt形式)を読み込む
    g = gt.load_graph(sys.argv[1])
    base, _ = os.path.splitext(sys.argv[1])    # 拡張子を除いた入力ファイル名
    
    # 入力されたネットワークの基本的な情報を表示
    N = g.num_vertices()
    M = g.num_edges()
    print(f"ノード数: {int(N)}, リンク数: {int(M)}\n")
    
    if g.is_directed():
        print("このネットワークは有向グラフです\n")
    else:
        print("このネットワークは無向グラフです\n")
    
    print("プロパティマップ一覧:")
    g.list_properties()
    
    print("\nフィルタ一覧:")
    print(g.get_filter_state())
    # フィルタで隠れているノードやリンクがあるか
    hidden = (g.num_vertices(ignore_filter = True) != N) or (g.num_edges(ignore_filter = True) != M)

    # ネットワークを描画して画像ファイルに保存(広がって見えるように)
    # 元のノード名("name")があればそれを, なければインデックスを表示する
    print(f"\nネットワークを描画中... ({base}.png)\n")
    gt.graph_draw(g,
                  pos = gt.sfdp_layout(g, cooling_step = 0.95, epsilon = 1e-2),
                  vertex_text = g.vp["name"] if "name" in g.vp else g.vertex_index,
                  output_size = (1000, 1000),
                  output = f"{base}.png")

    # 最大連結成分のみを抽出
    LC = gt.label_largest_component(g)       # 最大連結成分に属するかの真偽値のプロパティマップ
    view_LC = gt.GraphView(g, vfilt = LC)    # 最大連結成分のみのビュー
    N_lc = view_LC.num_vertices()
    # ビューを実際のネットワークにする
    # 入力にフィルタが設定されていた場合も, 隠れていた部分を削除してフィルタを解除するため常に行う
    g = gt.Graph(view_LC, prune = True)
    
    # 余分なリンクの除去
    gt.remove_self_loops(g)        # 自己ループ
    gt.remove_parallel_edges(g)    # 多重リンク
    
    # 入力データと異なるネットワークになった場合は描画＆ファイルに保存
    M_new = g.num_edges()
    if N != N_lc or M != M_new or hidden:
        print("ネットワークを分析に適した形に整形しました")
        if hidden:
            print("(フィルタで隠れていたノードやリンクは削除しました)")
        print(f"ノード数: {int(N_lc)}, リンク数: {int(M_new)}")
        print(f"\nネットワークを描画中... ({base}-processed.png)\n")
        gt.graph_draw(g,
                      pos = gt.sfdp_layout(g, cooling_step = 0.95, epsilon = 1e-2),
                      vertex_text = g.vp["name"] if "name" in g.vp else g.vertex_index,
                      output_size = (1000, 1000),
                      output = f"{base}-processed.png")
        g.save(f"{base}-processed.gt")
    else:
        print("既に分析に適したネットワークです")

except Exception as e:
    print(e)
    print(f"$ python3 {sys.argv[0]} [hoge.gt]")

