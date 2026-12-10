import json, numpy as np, cv2, pymupdf, sys
c = json.load(open('mwhn_cols_new.json'))
d = pymupdf.open('srcmat/mawangdui-hi.pdf')
for p in map(int, sys.argv[1:]):
    pix = d[p - 1].get_pixmap(dpi=80, colorspace=pymupdf.csGRAY)
    z = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width)
    im = cv2.cvtColor(z, cv2.COLOR_GRAY2BGR); H, W = z.shape
    for k, v in c.items():
        if v[0] != p: continue
        x, s = v[1], v[2]; col = (0, 160, 0) if len(v) > 3 else (0, 0, 255)
        cv2.line(im, (int((x + s * (.06 - .5)) * W), int(.06 * H)), (int((x + s * (.9 - .5)) * W), int(.9 * H)), col, 1)
        n = int(k[:-1]); cv2.putText(im, str(n), (int((x + s * (.04 - .5)) * W) - 6, 14 + (n % 2) * 12), 0, 0.38, (255, 0, 0), 1)
    cv2.imwrite(f'f{p}.png', im[:, int(W * .2):int(W * .86)])
