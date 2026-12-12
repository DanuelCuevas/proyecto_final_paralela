using SimuladorEntregas.Modelo;

namespace SimuladorEntregas.Validacion
{
    public static class Comparador
    {
        public static List<string> Diferencias(Resultado a, Resultado b)
        {
            List<string> diferencias = new List<string>();

            if (a.Cantidad != b.Cantidad) diferencias.Add("Cantidad");
            if (a.SumaSegundos != b.SumaSegundos) diferencias.Add("SumaSegundos");
            if (a.Min != b.Min) diferencias.Add("Min");
            if (a.Max != b.Max) diferencias.Add("Max");
            if (a.Hasta30 != b.Hasta30) diferencias.Add("Hasta30");
            if (a.Mas45 != b.Mas45) diferencias.Add("Mas45");

            return diferencias;
        }

        public static bool Coinciden(Resultado a, Resultado b)
        {
            return Diferencias(a, b).Count == 0;
        }

        public static string Texto(Resultado a, Resultado b)
        {
            List<string> dif = Diferencias(a, b);
            if (dif.Count == 0)
                return "Coinciden";
            return "NO coinciden en: " + string.Join(", ", dif);
        }
    }
}
