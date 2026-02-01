import time
import numpy as np
import matplotlib.pyplot as plt

import pywt
from skimage import data
from skimage.color import rgb2gray


def to_gray_float(img):
    """Převede obraz do odstínů šedi a normalizuje hodnoty do intervalu [0, 1]."""
    img = np.asarray(img)
    if img.ndim == 3:
        img = rgb2gray(img)
    img = img.astype(np.float64)
    if img.max() > 1.0:
        img = img / 255.0
    return img


def mse(a, b):
    """Střední kvadratická chyba (MSE)."""
    return float(np.mean((a - b) ** 2))


def psnr(a, b, data_range=1.0):
    """PSNR (Peak Signal-to-Noise Ratio) v dB pro data normalizovaná do [0,1]."""
    m = mse(a, b)
    if m == 0.0:
        return float("inf")
    return 10.0 * np.log10((data_range ** 2) / m)


def svd_compress(A, k):
    """
    Komprese pomocí zkrácené SVD:
    ponechá prvních k singulárních hodnot.
    """
    t0 = time.perf_counter()
    U, s, Vt = np.linalg.svd(A, full_matrices=False)
    t1 = time.perf_counter()

    k = int(k)
    U_k = U[:, :k]
    s_k = s[:k]
    Vt_k = Vt[:k, :]

    t2 = time.perf_counter()
    A_rec = (U_k * s_k) @ Vt_k
    t3 = time.perf_counter()

    # Počet ukládaných hodnot ~ U_k + s_k + Vt_k
    stored = U_k.size + s_k.size + Vt_k.size

    return A_rec, stored, (t1 - t0), (t3 - t2)


def wavelet_compress(A, keep_ratio=0.1, wavelet="haar", level=3):
    """
    Waveletová komprese pomocí prahování:
    ponechá pouze část koeficientů s největší absolutní hodnotou.
    """
    t0 = time.perf_counter()
    coeffs = pywt.wavedec2(A, wavelet=wavelet, level=level, mode="periodization")
    arr, slices = pywt.coeffs_to_array(coeffs)
    t1 = time.perf_counter()

    flat = np.abs(arr).ravel()
    n = flat.size
    keep = max(1, int(keep_ratio * n))

    # práh = (keep)-tý největší koeficient podle absolutní hodnoty
    # (jednoduchý přístup: částečné třídění)
    thresh = np.partition(flat, n - keep)[n - keep]
    arr_thr = np.where(np.abs(arr) >= thresh, arr, 0.0)

    t2 = time.perf_counter()
    coeffs_thr = pywt.array_to_coeffs(arr_thr, slices, output_format="wavedec2")
    A_rec = pywt.waverec2(coeffs_thr, wavelet=wavelet, mode="periodization")

    # oříznutí na původní rozměr (někdy se může lišit o pár pixelů)
    A_rec = A_rec[:A.shape[0], :A.shape[1]]

    A_rec = np.clip(A_rec, 0.0, 1.0)
    t3 = time.perf_counter()

    # počet nenulových koeficientů beru jako počet uložených hodnot
    stored = int(np.count_nonzero(arr_thr))

    return A_rec, stored, (t1 - t0), (t3 - t2)


def run_experiment(img, name, out_prefix):
    """Spustí testy SVD a waveletové komprese pro jeden obraz a uloží výsledky."""
    A = to_gray_float(img)
    m, n = A.shape
    original = A.size

    # nastavení experimentu
    ks = [5, 10, 20, 40, 80]
    keep_ratios = [0.02, 0.05, 0.10, 0.20, 0.40]
    wavelet = "haar"
    level = 3

    rows = []

    # testy SVD
    for k in ks:
        k_eff = min(k, min(m, n))
        A_rec, stored, t_comp, t_decomp = svd_compress(A, k_eff)
        cr = original / stored
        rows.append(("SVD", f"k={k_eff}", cr, psnr(A, A_rec), mse(A, A_rec), t_comp, t_decomp))

    # testy waveletů
    for r in keep_ratios:
        A_rec, stored, t_comp, t_decomp = wavelet_compress(A, keep_ratio=r, wavelet=wavelet, level=level)
        cr = original / stored
        rows.append(("Wavelet", f"keep={r:.2f}, L={level}", cr, psnr(A, A_rec), mse(A, A_rec), t_comp, t_decomp))

    # výpis tabulky do konzole
    print("\n" + "=" * 80)
    print(f"Image: {name}  shape={A.shape}")
    print("Method     Param                 CompRatio    PSNR(dB)     MSE          t_comp(s)   t_decomp(s)")
    print("-" * 80)
    for method, param, cr, p, msv, tc, td in rows:
        print(f"{method:<10} {param:<20} {cr:>10.3f}  {p:>10.3f}  {msv:>10.6f}  {tc:>10.4f}  {td:>10.4f}")

    # graf: PSNR vs poměr komprese
    svd_points = [(cr, p) for (method, _, cr, p, _, _, _) in rows if method == "SVD"]
    wav_points = [(cr, p) for (method, _, cr, p, _, _, _) in rows if method == "Wavelet"]

    plt.figure()
    if svd_points:
        x, y = zip(*svd_points)
        plt.plot(x, y, marker="o", linestyle="-", label="SVD")
    if wav_points:
        x, y = zip(*wav_points)
        plt.plot(x, y, marker="s", linestyle="-", label="Wavelet (Haar)")
    plt.xlabel("Compression ratio (original / stored)")
    plt.ylabel("PSNR (dB)")
    plt.title(f"{name}: PSNR vs compression ratio")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{out_prefix}_{name}_psnr.png", dpi=200)
    plt.close()

    # uložení ukázky rekonstrukce (jedno nastavení pro SVD a jedno pro wavelety)
    A_svd, _, _, _ = svd_compress(A, min(40, min(m, n)))
    A_wav, _, _, _ = wavelet_compress(A, keep_ratio=0.10, wavelet=wavelet, level=level)

    plt.figure(figsize=(9, 3))
    plt.subplot(1, 3, 1)
    plt.imshow(A, cmap="gray")
    plt.title("Original")
    plt.axis("off")

    plt.subplot(1, 3, 2)
    plt.imshow(A_svd, cmap="gray")
    plt.title("SVD (k=40)")
    plt.axis("off")

    plt.subplot(1, 3, 3)
    plt.imshow(A_wav, cmap="gray")
    plt.title("Haar (keep=0.10)")
    plt.axis("off")

    plt.tight_layout()
    plt.savefig(f"{out_prefix}_{name}_recon.png", dpi=200)
    plt.close()


def main():
    # výběr 3 standardních testovacích obrazů z knihovny skimage
    images = [
        (data.camera(), "camera"),
        (data.coins(), "coins"),
        (data.astronaut(), "astronaut"),  # bude převeden do odstínů šedi
    ]

    for img, name in images:
        run_experiment(img, name, out_prefix="results")


if __name__ == "__main__":
    main()
