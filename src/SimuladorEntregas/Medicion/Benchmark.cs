// ==========================================
//                  JORGE
// ==========================================

using System.Diagnostics;
using SimuladorEntregas.Procesamiento;

namespace SimuladorEntregas.Medicion
{
    public static class Benchmark
    {
        public const int Repeticiones = 7;

        public static double MedianaMs(IProcesador procesador, byte[] escenarios)
        {
            procesador.Procesar(escenarios);

            double[] tiempos = new double[Repeticiones];

            for (int r = 0; r < Repeticiones; r++)
            {
                Stopwatch reloj = Stopwatch.StartNew();
                procesador.Procesar(escenarios);
                reloj.Stop();

                tiempos[r] = reloj.Elapsed.TotalMilliseconds;
            }

            return Mediana(tiempos);
        }

        public static double Mediana(double[] valores)
        {
            double[] copia = (double[])valores.Clone();
            Array.Sort(copia);

            int medio = copia.Length / 2;
            if (copia.Length % 2 == 1)
                return copia[medio];

            return (copia[medio - 1] + copia[medio]) / 2;
        }
    }
}
