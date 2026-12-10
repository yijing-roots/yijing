#!/usr/bin/env python3
"""Images of the Zhouyi (short phrases, often 2 characters) found in research/texts outside the
explicit quotations; companion of echoes.py. usage: echoes_images.py > echoes_images.txt
(one line per hit: image | period book chapter context; MANY n when there are more than 12)."""
import sys,re
H=__import__('os').path.dirname(__import__('os').path.abspath(__file__)); sys.path.insert(0,H+'/../tools'); sys.path.insert(0,H)
import ancientuses as u, echoes as e
IM='亢龍 括囊 童蒙 婚媾 密雲 苞桑 碩果 鼫鼠 羝羊 觸藩 翰音 虎視 履虎尾 噬膚 枯楊 金夫 鴻漸 帝乙歸妹 箕子之明夷 喪羊 喪牛 載鬼 貫魚 黃裳 折足 覆公餗 濡其尾 曳其輪 豶豕 童牛 羸豕 號咷 虩虩 啞啞 先甲 後甲 先庚 月幾望 匪寇 履霜 堅冰 潛龍 見龍 飛龍 龍戰 玄黃 乾乾 惕若 窞 盤桓 邅如 班如 泣血 即鹿 虞 包蒙 需于 不速之客 輿尸 比之匪人 顯比 三驅 失前禽 復自道 牽復 輿說輻 夫妻反目 視履 素履 拔茅 茹以其彙 包荒 馮河 城復于隍 包羞 傾否 伏戎 同人于野 大車以載 撝謙 鳴謙 介于石 盱豫 由豫 冥豫 係小子 官有渝 幹父 幹母 甘臨 敦臨 觀我生 童觀 闚觀 屨校 何校 滅趾 滅鼻 乾胏 賁其趾 白馬翰如 束帛戔戔 剝牀 不遠復 頻復 迷復 无妄 畜牝牛 良馬逐 輿衛 舍爾靈龜 朵頤 顛頤 拂經 由頤 藉用白茅 棟橈 枯楊 過涉滅頂 習坎 樽酒簋貳 用缶 納約自牖 徽纆 叢棘 黃離 日昃之離 突如 焚如 死如 棄如 出涕沱若 戚嗟若 咸其拇 咸其腓 咸其股 憧憧 咸其脢 咸其輔 浚恆 振恆 係遯 肥遯 羝羊 藩決 晉如 摧如 愁如 衆允 鼫鼠 明夷于飛 夷于左股 南狩 入于左腹 閑有家 家人嗃嗃 婦子嘻嘻 有孚威如 睽孤 見豕負塗 載鬼 往遇雨 王臣蹇蹇 大蹇朋來 田獲三狐 負且乘 解而拇 弗損益之 十朋之龜 壯于前趾 莧陸 臀无膚 其行次且 牽羊 包有魚 以杞包瓜 含章 萃如 嗟如 齎咨涕洟 升虛邑 困于石 據于蒺藜 入于其宮 困于株木 赤紱 朱紱 困于葛藟 臲卼 井泥不食 舊井无禽 井谷射鮒 甕敝漏 井渫不食 井甃 井洌 寒泉 鼎顛趾 鼎有實 鼎耳革 雉膏 鼎黃耳 玉鉉 震來 匕鬯 億喪貝 躋于九陵 震蘇蘇 震索索 視矍矍 艮其背 艮其趾 艮其腓 艮其限 列其夤 艮其身 艮其輔 敦艮 鴻漸于干 鴻漸于磐 鴻漸于陸 鴻漸于木 鴻漸于陵 歸妹以娣 跛能履 眇能視 歸妹以須 愆期 其君之袂 女承筐 士刲羊 豐其蔀 日中見斗 豐其沛 日中見沬 折其右肱 豐其屋 闚其戶 闃其无人 旅瑣瑣 旅即次 懷其資 得童僕 焚其次 旅于處 射雉 鳥焚其巢 巽在牀下 用史巫 紛若 頻巽 田獲三品 先庚三日 喪其資斧 和兌 孚兌 來兌 商兌 引兌 渙奔其机 渙其躬 渙其群 渙有丘 匪夷所思 渙汗 苦節 甘節 安節 不出戶庭 不出門庭 鳴鶴 我有好爵 吾與爾靡之 得敵 或鼓或罷 或泣或歌 月幾望 馬匹亡 有孚攣如 翰音登于天 飛鳥以凶 過其祖 遇其妣 弗過防之 密雲不雨 公弋 弗遇過之 曳其輪 濡其尾 婦喪其茀 高宗伐鬼方 繻有衣袽 東鄰殺牛 濡其首 小狐汔濟 震用伐鬼方 君子之光'.split()
lines=e.zhouyi_lines()
units=u.load()
for im in dict.fromkeys(IM):
    imn=im.translate(e.NORM)
    hits=[]
    for per,unc,b,lab,t in units:
        tt=t.translate(e.NORM)
        for m in re.finditer(re.escape(imn),tt):
            p=m.start(); before=tt[max(0,p-150):p]
            sa=max(tt.rfind(x,0,p) for x in '．。；！？\n')+1
            se=min([tt.find(x,p) for x in '．。；！？\n' if tt.find(x,p)>=0] or [len(tt)])
            if e.EXPLICIT.search(before) or e.EXPLICIT.search(tt[sa:se+1]) or e.LATE_NOTE.search(tt[max(0,p-80):p+20]): continue
            hits.append((per,b,lab,tt[max(0,p-35):p+len(im)+25].replace('\n',' ')))
    if 0<len(hits)<=12:
        for h in hits: print(im,'|',*h)
    elif hits: print(im,'| MANY',len(hits))
