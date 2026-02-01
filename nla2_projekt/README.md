# NLA2 Project 3  
## Srovnání komprese dat pomocí SVD a waveletové transformace (Haar)

---

## Popis projektu
Tento projekt byl vytvořen v rámci předmětu **Numerická lineární algebra 2 (NLA2)**.
Cílem projektu je porovnat účinnost komprese obrazových dat pomocí:

- zkrácené singulární dekompozice (SVD),
- waveletové transformace (Haar).

Algoritmy jsou testovány na několika standardních testovacích obrazech
z knihovny `scikit-image`. Porovnáván je:

- poměr komprese,
- kvalita rekonstrukce (MSE, PSNR),
- čas komprese a dekomprese.

---

## Použité technologie
- Python 3.9 nebo novější
- NumPy
- PyWavelets
- scikit-image
- Matplotlib

---

## Struktura projektu
```
nla2_projekt/
 ├── main.py                # hlavní Python skript
 ├── requirements.txt       # seznam potřebných knihoven
 ├── README.md              # tento soubor
 ├── report/
 │   ├── report.tex         # LaTeX zdroj reportu
 │   └── report.pdf         # finální PDF report
 └── results/
     ├── results_camera_psnr.png
     └── results_camera_recon.png
```

---

## Instalace
V kořenové složce projektu spusťte následující příkaz:

```bash
python -m pip install -r requirements.txt
```

---

## Spuštění programu
Po úspěšné instalaci knihoven spusťte hlavní skript:

```bash
python main.py
```

---

## Výstupy programu

### Konzolový výstup
Program vypíše do konzole tabulky s naměřenými hodnotami pro jednotlivé obrazy:
- poměr komprese,
- PSNR,
- MSE,
- čas komprese a dekomprese.

### Grafické výstupy
Program automaticky uloží do složky projektu soubory ve formátu `.png`, které obsahují:
- graf závislosti PSNR na poměru komprese,
- ukázku rekonstrukce obrazu (originál, SVD, Haar wavelet).

Tyto soubory jsou použity také ve finálním PDF reportu.

---

## Použitá data
Experimenty jsou provedeny na standardních testovacích obrazech z knihovny
`scikit-image` (např. `camera`, `coins`, `astronaut`), které jsou běžně používány
pro testování algoritmů zpracování obrazu.

---

## Report
Finální zpráva je vypracována v systému **LaTeX** a obsahuje:
- úvod,
- popis použitých metod,
- experimentální výsledky,
- závěr.

Součástí repozitáře jsou:
- `report/report.tex` – zdrojový LaTeX soubor,
- `report/report.pdf` – finální PDF verze reportu.

---

## Autor
Toktarov Sanzhar
TOK0031 
VŠB – Technical University of Ostrava 
Předmět: Numerická lineární algebra 2
