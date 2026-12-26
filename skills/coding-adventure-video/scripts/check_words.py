#!/usr/bin/env python3
"""動画の言葉の検査(本人の指摘 2026-12-26 から)。語り・画面の文字・題・説明文を、1行1文のテキストで渡す。
  python3 check_words.py --say 語り.txt --text 画面と説明文.txt
--say は禁止の言葉に加えて、文の終わりが、ですます かも見る。--text は禁止の言葉だけ。
NG が1つでもあれば終了コード1。「確認」は文脈しだいなので、本当に見たままの意味で使っているかを人が見る(終了コードは変えない)。
"""
import argparse, pathlib, re, sys

NG = {  # 言葉: (正規表現, 言い換えの例)
    "塔": (r"塔", "棒グラフ・ブロックの高さ"),
    "盤": (r"(?<!基)盤(?!面)", "盤面・画面・フィールド"),
    "面(ゲームの)": (r"(?<![盤画場局正表地水断側全底斜路方])面(?!白|倒|積|す)", "ステージ・レベル"),
    "足す": (r"(?<![不満補])足[さしすせそ](?!算)", "「〜するようにしました」「さらに、〜」"),
    "AI+〜": (r"AI ?[+＋]", "「先読みするAI」のように文で言う"),
    "育てる(AIを)": (r"育て", "作る・学習させる・改良する"),
    "作りを直す": (r"作りを直", "改良する"),
    "手読み": (r"[0-9]手読み", "N手先まで読む"),
    "毎手": (r"毎手", "1手ごと"),
}
SEE = {
    "回収": (r"回収", "積む・片付ける・クリアする"),
    "あふれる": (r"あふれ", "入りきらない"),
    "届く": (r"届[くいきかけ]", "上までいっぱい・〜になる"),
    "探索": (r"探索", "何手も先まで考える(用語として説明した後ならよい)"),
}
POLITE = re.compile(r"(です|ます|ました|ません|でした|でしょう|ましょう|ください)(か|ね|よ|が)?[。!?！？]*$")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--say", nargs="*", default=[]); a.add_argument("--text", nargs="*", default=[])
    o = a.parse_args()
    if not (o.say or o.text):
        a.error("--say か --text にファイルを渡してください")
    ng = see = n = 0
    for kind, files in (("say", o.say), ("text", o.text)):
        for f in files:
            for i, l in enumerate(pathlib.Path(f).read_text().splitlines(), 1):
                l = l.strip()
                if not l or l.startswith("#"):
                    continue
                n += 1
                for k, (rx, alt) in NG.items():
                    if re.search(rx, l):
                        ng += 1; print(f"NG | {f}:{i} | {k} → {alt} | {l}")
                for k, (rx, alt) in SEE.items():
                    if re.search(rx, l):
                        see += 1; print(f"確認 | {f}:{i} | {k} → {alt} | {l}")
                if kind == "say":
                    for s in re.findall(r"[^。!?！？]+[。!?！？]*", l):
                        if s.strip() and not POLITE.search(s.strip()):
                            ng += 1; print(f"NG | {f}:{i} | ですますで終わっていない | {s.strip()}")
    if n == 0:
        print("NG | 読めた文が0行"); return 1
    print(f"{n}行 → NG {ng}、確認 {see}")
    return 1 if ng else 0


if __name__ == "__main__":
    sys.exit(main())
