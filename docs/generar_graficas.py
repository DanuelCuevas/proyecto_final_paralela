"""
Generador de gráficas a partir de los archivos CSV/XLSX del simulador de entregas.

Uso:
  python docs/generar_graficas.py
  python docs/generar_graficas.py ruta/a/carpeta_con_csvs

Genera:
  - docs/graficas/*.png (gráficas principales del equipo base + comparación de los 4 equipos)
  - docs/graficas/arodis/*.png (gráficas individuales de la corrida de Arodis)
"""

import csv
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import matplotlib.pyplot as plt


def parse_float(valor: str) -> float:
    return float(str(valor).strip().replace(",", "."))


def formato_miles(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def leer_csv(ruta: Path) -> list[dict[str, str]]:
    with ruta.open("r", encoding="utf-8-sig", newline="") as archivo:
        return list(csv.DictReader(archivo, delimiter=";"))


def leer_jorge_xlsx(ruta: Path) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Lee el Excel de Jorge corrigiendo las celdas de 3 decimales importadas sin coma."""
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(ruta) as z:
        ss = []
        if "xl/sharedStrings.xml" in z.namelist():
            ss = ["".join(si.itertext()) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", ns)]
        sheet_xml = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))

    filas_raw = []
    for row in sheet_xml.findall(".//s:row", ns):
        vals = []
        for c in row.findall("s:c", ns):
            v = c.find("s:v", ns)
            if c.attrib.get("t") == "s" and v is not None:
                vals.append(ss[int(v.text)])
            elif v is not None:
                vals.append(v.text)
            else:
                vals.append("".join(c.itertext()))
        if any(vals):
            filas_raw.append(vals)

    def fix_ms(val: str) -> str:
        s = str(val).strip()
        if "," not in s and "." not in s and s.isdigit() and len(s) >= 4:
            return f"{int(s[:-3])},{s[-3:]}"
        return s

    por_hilos = []
    por_tamano = []
    modo = None
    for row in filas_raw:
        if row[0] == "Hilos":
            modo = "hilos"
            continue
        if row[0] == "Simulaciones":
            modo = "tamano"
            continue
        if modo == "hilos":
            por_hilos.append({
                "Hilos": row[0],
                "Paralelo (ms)": fix_ms(row[1]),
                "Speedup": row[2],
                "Eficiencia": row[3],
            })
        elif modo == "tamano":
            por_tamano.append({
                "Simulaciones": row[0],
                "Secuencial (ms)": fix_ms(row[4]),
                "Paralelo (ms)": fix_ms(row[5]),
                "Speedup": row[6],
                "Paralelo con lock (ms)": fix_ms(row[7]),
            })
    return por_tamano, por_hilos


def grafica_tiempos_sec_vs_par(filas: list[dict[str, str]], salida: Path, titulo_extra: str = "") -> None:
    etiquetas = [formato_miles(int(f["Simulaciones"])) for f in filas]
    sec = [parse_float(f["Secuencial (ms)"]) for f in filas]
    par = [parse_float(f["Paralelo (ms)"]) for f in filas]

    x = list(range(len(etiquetas)))
    ancho = 0.35

    fig, ax = plt.subplots(figsize=(8, 4.8))
    b1 = ax.bar([i - ancho / 2 for i in x], sec, ancho, label="Secuencial", color="#4C78A8")
    b2 = ax.bar([i + ancho / 2 for i in x], par, ancho, label="Paralelo (acumuladores locales)", color="#54A24B")

    ax.set_title(f"Tiempo de ejecución: Secuencial vs Paralelo{titulo_extra}")
    ax.set_xlabel("Cantidad de simulaciones")
    ax.set_ylabel("Tiempo mediano (ms)")
    ax.set_xticks(x)
    ax.set_xticklabels(etiquetas)
    ax.set_ylim(0, max(sec + par) * 1.18)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    for barras in (b1, b2):
        for barra in barras:
            h = barra.get_height()
            ax.annotate(
                f"{h:.3f}".replace(".", ","),
                xy=(barra.get_x() + barra.get_width() / 2, h),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=9,
            )

    fig.tight_layout()
    fig.savefig(salida, dpi=150)
    plt.close(fig)


def grafica_comparacion_lock(filas: list[dict[str, str]], salida: Path, titulo_extra: str = "") -> None:
    etiquetas = [formato_miles(int(f["Simulaciones"])) for f in filas]
    sec = [parse_float(f["Secuencial (ms)"]) for f in filas]
    par = [parse_float(f["Paralelo (ms)"]) for f in filas]
    ing = [parse_float(f["Paralelo con lock (ms)"]) for f in filas]

    x = list(range(len(etiquetas)))
    ancho = 0.25

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    b1 = ax.bar([i - ancho for i in x], sec, ancho, label="Secuencial", color="#4C78A8")
    b2 = ax.bar(x, par, ancho, label="Paralelo (locales)", color="#54A24B")
    b3 = ax.bar([i + ancho for i in x], ing, ancho, label="Paralelo ingenuo (lock)", color="#E45756")

    ax.set_title(f"Impacto de la sincronización: Secuencial vs Paralelo vs Ingenuo (lock){titulo_extra}")
    ax.set_xlabel("Cantidad de simulaciones")
    ax.set_ylabel("Tiempo mediano (ms)")
    ax.set_xticks(x)
    ax.set_xticklabels(etiquetas)
    ax.set_ylim(0, max(ing) * 1.15)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    for barras in (b1, b2, b3):
        for barra in barras:
            h = barra.get_height()
            ax.annotate(
                f"{h:.2f}".replace(".", ","),
                xy=(barra.get_x() + barra.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8,
            )

    fig.tight_layout()
    fig.savefig(salida, dpi=150)
    plt.close(fig)


def grafica_speedup_por_tamano(filas: list[dict[str, str]], salida: Path, titulo_extra: str = "") -> None:
    etiquetas = [formato_miles(int(f["Simulaciones"])) for f in filas]
    speedups = [parse_float(f["Speedup"]) for f in filas]

    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    barras = ax.bar(etiquetas, speedups, width=0.5, color="#F58518")
    ax.axhline(1.0, color="gray", linestyle="--", linewidth=1, label="Sin mejora (1,00x)")

    ax.set_title(f"Speedup según cantidad de simulaciones{titulo_extra}")
    ax.set_xlabel("Cantidad de simulaciones")
    ax.set_ylabel("Speedup (veces)")
    ax.set_ylim(0, max(speedups + [1.0]) * 1.25)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    for barra in barras:
        h = barra.get_height()
        ax.annotate(
            f"{h:.2f}x".replace(".", ","),
            xy=(barra.get_x() + barra.get_width() / 2, h),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )

    fig.tight_layout()
    fig.savefig(salida, dpi=150)
    plt.close(fig)


def grafica_speedup_por_hilos(filas: list[dict[str, str]], salida: Path, titulo_extra: str = "") -> None:
    hilos = [int(f["Hilos"]) for f in filas]
    speedups = [parse_float(f["Speedup"]) for f in filas]
    tiempos = [parse_float(f["Paralelo (ms)"]) for f in filas]

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.plot(hilos, hilos, linestyle="--", color="gray", label="Speedup ideal (lineal)")
    ax.plot(hilos, speedups, marker="o", linewidth=2.5, markersize=8, color="#4C78A8", label="Speedup medido")

    for h, sp, ms in zip(hilos, speedups, tiempos):
        ax.annotate(
            f"{sp:.2f}x ({ms:.2f} ms)".replace(".", ","),
            xy=(h, sp),
            xytext=(0, 10),
            textcoords="offset points",
            ha="center",
            fontsize=9,
        )

    ax.set_title(f"Speedup según cantidad de hilos (1 000 000 simulaciones){titulo_extra}")
    ax.set_xlabel("Cantidad de hilos (MaxDegreeOfParallelism)")
    ax.set_ylabel("Speedup respecto a la versión secuencial")
    ax.set_xticks(hilos)
    ax.set_ylim(0, max(hilos) * 1.05)
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)

    fig.tight_layout()
    fig.savefig(salida, dpi=150)
    plt.close(fig)


def grafica_comparacion_equipos(equipos_datos: list[tuple[str, str, list[dict[str, str]], list[dict[str, str]]]], salida: Path) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

    etiquetas_tam = ["10 000", "100 000", "1 000 000"]
    x = list(range(len(etiquetas_tam)))
    n_eq = len(equipos_datos)
    ancho = 0.8 / n_eq

    for idx, (nombre, color, filas_tam, _) in enumerate(equipos_datos):
        sp = [parse_float(f["Speedup"]) for f in filas_tam]
        offset = (idx - (n_eq - 1) / 2) * ancho
        pos = [i + offset for i in x]
        barras = ax1.bar(pos, sp, ancho, label=nombre, color=color)
        for b in barras:
            h = b.get_height()
            ax1.annotate(
                f"{h:.2f}".replace(".", ","),
                xy=(b.get_x() + b.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=7.5,
            )

    ax1.axhline(1.0, color="gray", linestyle="--", linewidth=1, label="Base secuencial (1,00x)")
    ax1.set_title("Speedup por tamaño según equipo")
    ax1.set_xlabel("Cantidad de simulaciones")
    ax1.set_ylabel("Speedup (veces)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(etiquetas_tam)
    ax1.set_ylim(0, 5.0)
    ax1.legend(fontsize=8)
    ax1.grid(axis="y", linestyle="--", alpha=0.5)

    for nombre, color, _, filas_hil in equipos_datos:
        hilos = [int(f["Hilos"]) for f in filas_hil]
        sp = [parse_float(f["Speedup"]) for f in filas_hil]
        ax2.plot(hilos, sp, marker="o", linewidth=2.2, markersize=7, color=color, label=nombre)
        ax2.annotate(
            f"{sp[-1]:.2f}x".replace(".", ","),
            xy=(hilos[-1], sp[-1]),
            xytext=(6, 0),
            textcoords="offset points",
            va="center",
            fontsize=8.5,
            fontweight="bold",
            color=color,
        )

    ax2.axhline(1.0, color="gray", linestyle="--", linewidth=1)
    ax2.set_title("Speedup por hilos según equipo (1 000 000 sim.)")
    ax2.set_xlabel("Cantidad de hilos")
    ax2.set_ylabel("Speedup (veces)")
    ax2.set_xticks([1, 2, 4, 8])
    ax2.set_xlim(0.7, 9.2)
    ax2.set_ylim(0, 4.8)
    ax2.legend(fontsize=8)
    ax2.grid(True, linestyle="--", alpha=0.5)

    fig.tight_layout()
    fig.savefig(salida, dpi=150)
    plt.close(fig)


def main() -> None:
    carpeta_script = Path(__file__).resolve().parent
    carpeta_datos = carpeta_script / "datos"
    carpeta_salida = carpeta_script / "graficas"
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    # 1. Gráficas principales (Danuel como equipo base o carpeta pasada por argumento)
    if len(sys.argv) > 1:
        carpeta_entrada = Path(sys.argv[1]).resolve()
        csv_tamano = carpeta_entrada / "resultados_por_tamano.csv"
        csv_hilos = carpeta_entrada / "resultados_por_hilos.csv"
    else:
        csv_tamano = carpeta_datos / "resultados_por_tamano-Danuel.csv"
        csv_hilos = carpeta_datos / "resultados_por_hilos-Danuel.csv"

    if not csv_tamano.exists() or not csv_hilos.exists():
        print("No se encontraron los archivos CSV base en:", csv_tamano.parent)
        sys.exit(1)

    filas_tamano = leer_csv(csv_tamano)
    filas_hilos = leer_csv(csv_hilos)

    generadas = [
        carpeta_salida / "01_tiempos_secuencial_vs_paralelo.png",
        carpeta_salida / "02_comparacion_con_lock.png",
        carpeta_salida / "03_speedup_por_tamano.png",
        carpeta_salida / "04_speedup_por_hilos.png",
    ]
    grafica_tiempos_sec_vs_par(filas_tamano, generadas[0])
    grafica_comparacion_lock(filas_tamano, generadas[1])
    grafica_speedup_por_tamano(filas_tamano, generadas[2])
    grafica_speedup_por_hilos(filas_hilos, generadas[3])

    # 2. Gráficas individuales de Arodis (si existen sus CSVs)
    arodis_tam = carpeta_datos / "resultados_por_tamano_arodis.csv"
    arodis_hil = carpeta_datos / "resultados_por_hilos_arodis.csv"
    if arodis_tam.exists() and arodis_hil.exists():
        out_arodis = carpeta_salida / "arodis"
        out_arodis.mkdir(parents=True, exist_ok=True)
        f_a_tam = leer_csv(arodis_tam)
        f_a_hil = leer_csv(arodis_hil)
        rutas_arodis = [
            out_arodis / "01_tiempos_secuencial_vs_paralelo.png",
            out_arodis / "02_comparacion_con_lock.png",
            out_arodis / "03_speedup_por_tamano.png",
            out_arodis / "04_speedup_por_hilos.png",
        ]
        grafica_tiempos_sec_vs_par(f_a_tam, rutas_arodis[0], " — Arodis")
        grafica_comparacion_lock(f_a_tam, rutas_arodis[1], " — Arodis")
        grafica_speedup_por_tamano(f_a_tam, rutas_arodis[2], " — Arodis")
        grafica_speedup_por_hilos(f_a_hil, rutas_arodis[3], " — Arodis")
        generadas.extend(rutas_arodis)

    # 3. Gráfica comparativa de todos los equipos disponibles
    equipos = [("Danuel (i5-8365U)", "#4C78A8", filas_tamano, filas_hilos)]
    y_tam = carpeta_datos / "yandel_por_tamano.csv"
    y_hil = carpeta_datos / "yandel_por_hilos.csv"
    if y_tam.exists() and y_hil.exists():
        equipos.append(("Yandel (i5-13420H)", "#54A24B", leer_csv(y_tam), leer_csv(y_hil)))

    j_xlsx = carpeta_datos / "paralela final Jorge.xlsx"
    if j_xlsx.exists():
        j_tam, j_hil = leer_jorge_xlsx(j_xlsx)
        equipos.append(("Jorge", "#E45756", j_tam, j_hil))

    if arodis_tam.exists() and arodis_hil.exists():
        equipos.append(("Arodis", "#9C755F", leer_csv(arodis_tam), leer_csv(arodis_hil)))

    if len(equipos) >= 2:
        comp_path = carpeta_salida / "05_comparacion_equipos.png"
        grafica_comparacion_equipos(equipos, comp_path)
        generadas.append(comp_path)

    print("Gráficas generadas correctamente:")
    for ruta in generadas:
        print(" ", ruta)


if __name__ == "__main__":
    main()
