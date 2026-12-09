// ==========================================
//                  DANUEL
// ==========================================

namespace SimuladorEntregas.Modelo
{
    // promedio y porcentajes, se sacan al final con los totales
    // las dos versiones usan estas funciones para que redondeen igual
    public static class Estadisticas
    {
        // redondea a 2 decimales (0,125 -> 0,13)
        public static decimal Redondear(decimal valor)
        {
            return Math.Round(valor, 2, MidpointRounding.AwayFromZero);
        }

        public static decimal PromedioMinutos(Resultado r)
        {
            if (r.Cantidad == 0)
                return 0; // para no dividir entre 0

            decimal promedio = (decimal)r.SumaSegundos / r.Cantidad / 60;
            return Redondear(promedio);
        }

        public static decimal Porcentaje(long parte, long total)
        {
            if (total == 0)
                return 0;

            return Redondear((decimal)parte * 100 / total);
        }

        public static decimal Minutos(int segundos)
        {
            return Redondear((decimal)segundos / 60);
        }
    }
}
