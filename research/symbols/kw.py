import os, re, sys
KW = {
'Tree': ('tree|mulberry', 'arbre|mûrier'), 'Horse': ('horse', 'cheval|chevaux'), 'Woman': ('woman|women|bride', 'femme|fille'),
'Child': ('child|infant', 'enfant'), 'Cauldron': ('tripod|cauldron|\\bding\\b', 'chaudron|trépied'), 'Moon': ('moon', 'lune'),
'Bird': ('bird|nest', 'oiseau|nid'), 'Arrow': ('arrow|archer', 'flèche|archer'), 'Broom': ('broom|sweep', 'balai|balay'),
'Flag': ('banner|flag', 'bannière|étendard|drapeau'), 'Fish': ('fish', 'poisson'), 'House': ('house|dwelling|roof', 'maison|demeure'),
'Jade': ('jade', 'jade'), 'Basket': ('basket|winnow', 'panier|corbeille'), 'Knife': ('knife|blade', 'couteau'),
'Ox': ('\\box\\b|oxen|cattle|bull', 'bœuf|boeuf|taureau'), 'Wheat': ('wheat|millet|harvest', 'blé|millet|moisson'),
'Hand': ('hand', 'main'), 'Shell': ('cowr|shell', 'cauri|coquill'), 'Eye': ('\\beyes?\\b', '\\byeux|oeil|œil'),
'Heart': ('heart', 'coeur|cœur'), 'Crossroads': ('road|crossroad', 'chemin|carrefour|route'), 'Foot': ('\\bfoot|feet|footprint', '\\bpied|empreinte'),
'Abyss': ('\\bpit\\b|pits', 'fosse|gouffre'), 'Door': ('\\bdoor|\\bgate', '\\bporte'), 'Axe': ('\\baxe|\\byue\\b|halberd', '\\bhache'),
'Mouth': ('mouth|tongue', 'bouche|langue'), 'Skeleton': ('bones|burial|corpse', '\\bos\\b|ossements|cadavre'),
'Temple': ('temple|ancestral hall', 'temple'), 'Bell': ('\\bbells?\\b', 'cloche'), 'Mountain': ('mountain', 'montagne|mont\\b'),
'Head': ('\\bhead', '\\btête'), 'Clothes': ('cloth|robe|garment', 'vêtement|habit|robe'), 'Sun': ('\\bsuns?\\b|dawn|dusk', 'soleil|aurore'),
'Seed': ('\\bseed|sprout', 'graine|germe|semence'), 'Flower': ('flower|blossom', '\\bfleur'), 'Chariot': ('chariot', '\\bchars?\\b'),
'Water': ('water|river', '\\beaux?\\b|rivière'), 'Staff': ('\\bstaff|\\bstick|\\brod\\b', 'bâton'), 'Dance': ('danc', '\\bdans'),
'Plough': ('plough|plow', 'labour|charrue'), 'Vase': ('vessel|vase', '\\bvase|récipient'),
}
def best(text, pat, n=1, w=500):
    hits = [m.start() for m in re.finditer(pat, text, re.I)]
    if not hits: return []
    scores = []
    for h in hits:
        sc = sum(1 for x in hits if abs(x - h) < w)
        scores.append((sc, h))
    scores.sort(reverse=True); out = []
    for sc, h in scores:
        if all(abs(h - o) > 2 * w for _, o in out): out.append((sc, h))
        if len(out) >= n: break
    res = []
    for sc, h in out:
        pg = text.rfind('@@', 0, h); tag = text[pg:pg + 20].split('\n')[0]
        res.append((len(hits), tag, re.sub(r'\s+', ' ', text[max(0, h - w // 2):h + w])))
    return res
if __name__ == '__main__':
    B = {k: open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'srcmat', 'symbols', k + '.txt')).read() for k in ('rutt', 'chang', 'granet')}
    for sym, (en, fr) in KW.items():
        print(f'##### {sym}')
        for k, t in B.items():
            for n, tag, s in best(t, fr if k == 'granet' else en):
                print(f'[{k} {tag} n={n}] {s}')
