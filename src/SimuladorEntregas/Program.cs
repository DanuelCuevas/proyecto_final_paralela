// ==========================================
//                  JORGE
// ==========================================

using System.Globalization;
using System.Text;
using SimuladorEntregas.Datos;
using SimuladorEntregas.Medicion;
using SimuladorEntregas.Modelo;
using SimuladorEntregas.Procesamiento;
using SimuladorEntregas.Validacion;

CultureInfo.CurrentCulture = new CultureInfo("es-ES");
Console.OutputEncoding = Encoding.UTF8;

int[] cantidades = { 10000, 100000, 1000000 };

ProcesadorSecuencial secuencial = new ProcesadorSecuencial();
ProcesadorParalelo paralelo = new ProcesadorParalelo();
ProcesadorParaleloIngenuo ingenuo = new ProcesadorParaleloIngenuo();

StringBuilder csvTamano = new StringBuilder();
csvTamano.AppendLine("Simulaciones;Promedio (min);Hasta 30 min (%);Mas de 45 min (%);Secuencial (ms);Paralelo (ms);Speedup;Paralelo con lock (ms);Validacion");

Console.WriteLine("SIMULADOR DE TIEMPOS DE ENTREGA");
Console.WriteLine("Procesador: " + InfoEquipo.Procesador());
Console.WriteLine("Nucleos logicos: " + InfoEquipo.NucleosLogicos());
Console.WriteLine("Mediciones: 1 de calentamiento + " + Benchmark.Repeticiones + " (se usa la mediana)");
Console.WriteLine("Semilla: " + GeneradorEscenarios.Semilla);

foreach (int n in cantidades)
{
    byte[] escenarios = GeneradorEscenarios.Generar(n);

    Resultado rSec = secuencial.Procesar(escenarios);
    Resultado rPar = paralelo.Procesar(escenarios);
    Resultado rIng = ingenuo.Procesar(escenarios);

    double msSec = Benchmark.MedianaMs(secuencial, escenarios);
    double msPar = Benchmark.MedianaMs(paralelo, escenarios);
    double msIng = Benchmark.MedianaMs(ingenuo, escenarios);
    double speedup = msSec / msPar;

    Console.WriteLine();
    Console.WriteLine("-------------------------------------------------------");
    Console.WriteLine("Simulaciones:                  " + rSec.Cantidad);
    Console.WriteLine("Suma total:                    " + rSec.SumaSegundos + " segundos");
    Console.WriteLine("Tiempo promedio de entrega:    " + Estadisticas.PromedioMinutos(rSec).ToString("0.00") + " minutos");
    Console.WriteLine("Tiempo minimo / maximo:        " + Estadisticas.Minutos(rSec.Min) + " / " + Estadisticas.Minutos(rSec.Max) + " minutos");
    Console.WriteLine("Entregas hasta 30 minutos:     " + rSec.Hasta30 + " (" + Estadisticas.Porcentaje(rSec.Hasta30, rSec.Cantidad).ToString("0.00") + " %)");
    Console.WriteLine("Entregas de mas de 45 minutos: " + rSec.Mas45 + " (" + Estadisticas.Porcentaje(rSec.Mas45, rSec.Cantidad).ToString("0.00") + " %)");
    Console.WriteLine("Validacion sec. vs paralelo:   " + Comparador.Texto(rSec, rPar));
    Console.WriteLine("Validacion sec. vs ingenuo:    " + Comparador.Texto(rSec, rIng));
    Console.WriteLine("Tiempo secuencial / paralelo:  " + msSec.ToString("0.000") + " / " + msPar.ToString("0.000") + " ms");
    Console.WriteLine("Speedup:                       " + speedup.ToString("0.00") + " veces");
    Console.WriteLine("Paralelo ingenuo (lock):       " + msIng.ToString("0.000") + " ms");

    csvTamano.AppendLine(n + ";"
        + Estadisticas.PromedioMinutos(rSec).ToString("0.00") + ";"
        + Estadisticas.Porcentaje(rSec.Hasta30, rSec.Cantidad).ToString("0.00") + ";"
        + Estadisticas.Porcentaje(rSec.Mas45, rSec.Cantidad).ToString("0.00") + ";"
        + msSec.ToString("0.000") + ";"
        + msPar.ToString("0.000") + ";"
        + speedup.ToString("0.00") + ";"
        + msIng.ToString("0.000") + ";"
        + Comparador.Texto(rSec, rPar));
}

Console.WriteLine();
Console.WriteLine("-------------------------------------------------------");
Console.WriteLine("Speedup segun cantidad de hilos (1 000 000 simulaciones)");
byte[] grande = GeneradorEscenarios.Generar(1000000);
double base1 = Benchmark.MedianaMs(secuencial, grande);

StringBuilder csvHilos = new StringBuilder();
csvHilos.AppendLine("Hilos;Paralelo (ms);Speedup;Eficiencia");

int[] hilos = { 1, 2, 4, 8 };
foreach (int h in hilos)
{
    paralelo.MaxHilos = h;
    double ms = Benchmark.MedianaMs(paralelo, grande);
    double sp = base1 / ms;
    Console.WriteLine("  " + h + " hilo(s): " + ms.ToString("0.000") + " ms  -> speedup " + sp.ToString("0.00"));
    csvHilos.AppendLine(h + ";" + ms.ToString("0.000") + ";" + sp.ToString("0.00") + ";" + (sp / h).ToString("0.00"));
}
paralelo.MaxHilos = -1;

Directory.CreateDirectory("resultados");
string archivoTamano = Path.GetFullPath(Path.Combine("resultados", "resultados_por_tamano.csv"));
string archivoHilos = Path.GetFullPath(Path.Combine("resultados", "resultados_por_hilos.csv"));
File.WriteAllText(archivoTamano, csvTamano.ToString(), new UTF8Encoding(true));
File.WriteAllText(archivoHilos, csvHilos.ToString(), new UTF8Encoding(true));

Console.WriteLine();
Console.WriteLine("Resultados guardados en:");
Console.WriteLine("  " + archivoTamano);
Console.WriteLine("  " + archivoHilos);
