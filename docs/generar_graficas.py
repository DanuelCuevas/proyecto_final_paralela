
import csv
import sys
from pathlib import Path
import matplotlib.pyplot as plt


def parse_float(valor: str) -> float:
    return float(valor.strip().replace(",", "."))


def formato_miles(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def leer_csv(ruta: Path) -> list[dict[str, str]]:
    with ruta.open("r", encoding="utf-8-sig", newline="") as archivo:
        return list(csv.DictReader(archivo, delimiter=";"))


def grafica_tiempos_sec_vs_par(filas: list[dict[str, str]], salida: Path) -> None:
    etiquetas = [formato_miles(int(f["Simulaciones"])) for f in filas]
    sec = [parse_float(f["Secuencial (ms)"]) for f in filas]
    par = [parse_float(f["Paralelo (ms)"]) for f in filas]

    x = list(range(len(etiquetas)))
    ancho = 0.35

    fig, ax = plt.subplots(figsize=(8, 4.8))
    b1 = ax.bar([i - ancho / 2 for i in x], sec, ancho, label="Secuencial", color="#4C78A8")
    b2 = ax.bar([i + ancho / 2 for i in x], par, ancho, label="Paralelo (acumuladores locales)", color="#54A24B")

    ax.set_title("Tiempo de ejecución: Secuencial vs Paralelo")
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


def grafica_comparacion_lock(filas: list[dict[str, str]], salida: Path) -> None:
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

    ax.set_title("Impacto de la sincronización: Secuencial vs Paralelo vs Ingenuo (lock)")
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


def grafica_speedup_por_tamano(filas: list[dict[str, str]], salida: Path) -> None:
    etiquetas = [formato_miles(int(f["Simulaciones"])) for f in filas]
    speedups = [parse_float(f["Speedup"]) for f in filas]

    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    barras = ax.bar(etiquetas, speedups, width=0.5, color="#F58518")
    ax.axhline(1.0, color="gray", linestyle="--", linewidth=1, label="Sin mejora (1,00x)")

    ax.set_title("Speedup según cantidad de simulaciones")
    ax.set_xlabel("Cantidad de simulaciones")
    ax.set_ylabel("Speedup (veces)")
    ax.set_ylim(0, max(speedups) * 1.25)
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


def grafica_speedup_por_hilos(filas: list[dict[str, str]], salida: Path) -> None:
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

    ax.set_title("Speedup según cantidad de hilos (1 000 000 simulaciones)")
    ax.set_xlabel("Cantidad de hilos (MaxDegreeOfParallelism)")
    ax.set_ylabel("Speedup respecto a la versión secuencial")
    ax.set_xticks(hilos)
    ax.set_ylim(0, max(hilos) * 1.05)
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)

    fig.tight_layout()
    fig.savefig(salida, dpi=150)
    plt.close(fig)


def grafica_comparacion_equipos(carpeta_datos: Path, salida: Path) -> None:
    equipos = [
        ("Danuel (i5-8365U)", "danuel", "#4C78A8"),
        ("Yandel (i5-13420H)", "yandel", "#54A24B"),
        ("Jorge", "jorge", "#E45756"),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5))

    # Panel 1: Speedup por tamaño
    etiquetas_tam = ["10 000", "100 000", "1 000 000"]
    x = list(range(len(etiquetas_tam)))
    ancho = 0.25

    for idx, (nombre, prefijo, color) in enumerate(equipos):
        filas = leer_csv(carpeta_datos / f"{prefijo}_por_tamano.csv")
        sp = [parse_float(f["Speedup"]) for f in filas]
        pos = [i + (idx - 1) * ancho for i in x]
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
                fontsize=8,
            )

    ax1.axhline(1.0, color="gray", linestyle="--", linewidth=1, label="Base secuencial (1,00x)")
    ax1.set_title("Speedup por tamaño según equipo")
    ax1.set_xlabel("Cantidad de simulaciones")
    ax1.set_ylabel("Speedup (veces)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(etiquetas_tam)
    ax1.set_ylim(0, 5.0)
    ax1.legend(fontsize=8.5)
    ax1.grid(axis="y", linestyle="--", alpha=0.5)

    # Panel 2: Speedup por hilos (1 000 000 simulaciones)
    for nombre, prefijo, color in equipos:
        filas = leer_csv(carpeta_datos / f"{prefijo}_por_hilos.csv")
        hilos = [int(f["Hilos"]) for f in filas]
        sp = [parse_float(f["Speedup"]) for f in filas]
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
    ax2.set_xlim(0.7, 9.0)
    ax2.set_ylim(0, 4.8)
    ax2.legend(fontsize=8.5)
    ax2.grid(True, linestyle="--", alpha=0.5)

    fig.tight_layout()
    fig.savefig(salida, dpi=150)
    plt.close(fig)


def main() -> None:
    carpeta_script = Path(__file__).resolve().parent
    carpeta_salida = carpeta_script / "graficas"
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    if len(sys.argv) > 1:
        carpeta_entrada = Path(sys.argv[1]).resolve()
        csv_tamano = carpeta_entrada / "resultados_por_tamano.csv"
        csv_hilos = carpeta_entrada / "resultados_por_hilos.csv"
    else:
        carpeta_datos = carpeta_script / "datos"
        csv_tamano = carpeta_datos / "danuel_por_tamano.csv"
        csv_hilos = carpeta_datos / "danuel_por_hilos.csv"
        if not csv_tamano.exists():
            csv_tamano = carpeta_script / "resultados_por_tamano.csv"
            csv_hilos = carpeta_script / "resultados_por_hilos.csv"

    if not csv_tamano.exists() or not csv_hilos.exists():
        print("No se encontraron los archivos CSV requeridos.")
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

    carpeta_datos = carpeta_script / "datos"
    if (carpeta_datos / "danuel_por_tamano.csv").exists() and (carpeta_datos / "yandel_por_tamano.csv").exists() and (carpeta_datos / "jorge_por_tamano.csv").exists():
        comp_path = carpeta_salida / "05_comparacion_equipos.png"
        grafica_comparacion_equipos(carpeta_datos, comp_path)
        generadas.append(comp_path)

    print("Gráficas generadas correctamente:")
    for ruta in generadas:
        print(" ", ruta)


if __name__ == "__main__":
    main()
