// ==========================================
//                  DANUEL
// ==========================================

namespace SimuladorEntregas.Datos
{
    // genera todos los numeros de trafico antes de medir,
    // asi la version secuencial y la paralela usan los mismos datos
    public static class GeneradorEscenarios
    {
        public const int Semilla = 2026;

        // n*3 numeros entre 0 y 99 (3 por cada entrega, uno por tramo)
        public static byte[] Generar(int n, int semilla = Semilla)
        {
            byte[] escenarios = new byte[n * 3];
            Random random = new Random(semilla); // con la misma semilla siempre salen los mismos

            for (int i = 0; i < escenarios.Length; i++)
            {
                escenarios[i] = (byte)random.Next(0, 100);
            }

            return escenarios;
        }
    }
}
