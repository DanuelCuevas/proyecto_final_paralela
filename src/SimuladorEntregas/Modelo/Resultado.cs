// ==========================================
//                  DANUEL
// ==========================================

namespace SimuladorEntregas.Modelo
{
    // aqui se guardan los totales de las entregas
    public class Resultado
    {
        public long Cantidad = 0;
        public long SumaSegundos = 0;   // long porque con 1 millon de entregas no cabe en int
        public int Min = int.MaxValue;  // empieza en el maximo para que cualquier tiempo sea menor
        public int Max = 0;
        public long Hasta30 = 0;
        public long Mas45 = 0;

        // suma una entrega a los totales
        public void Agregar(int segundos)
        {
            Cantidad++;
            SumaSegundos += segundos;

            if (segundos < Min)
                Min = segundos;

            if (segundos > Max)
                Max = segundos;

            if (segundos <= Tramos.Limite30Min)
                Hasta30++;

            if (segundos > Tramos.Limite45Min)
                Mas45++;
        }

        // junta dos resultados en uno (lo usa la version paralela al final)
        public static Resultado Combinar(Resultado a, Resultado b)
        {
            Resultado r = new Resultado();
            r.Cantidad = a.Cantidad + b.Cantidad;
            r.SumaSegundos = a.SumaSegundos + b.SumaSegundos;
            r.Min = Math.Min(a.Min, b.Min);
            r.Max = Math.Max(a.Max, b.Max);
            r.Hasta30 = a.Hasta30 + b.Hasta30;
            r.Mas45 = a.Mas45 + b.Mas45;
            return r;
        }

        public override string ToString()
        {
            return "Cantidad=" + Cantidad + ", Suma=" + SumaSegundos + ", Min=" + Min + ", Max=" + Max
                 + ", Hasta30=" + Hasta30 + ", Mas45=" + Mas45;
        }
    }
}
