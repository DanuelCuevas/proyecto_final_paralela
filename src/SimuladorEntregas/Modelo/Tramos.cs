// ==========================================
//                  DANUEL
// ==========================================

namespace SimuladorEntregas.Modelo
{
    public static class Tramos
    {
        // tiempo base de cada tramo en segundos (8, 12 y 5 minutos)
        public const int Tramo1 = 480;
        public const int Tramo2 = 720;
        public const int Tramo3 = 300;

        // limites para contar las entregas
        // hasta 30 min cuenta si es <= y mas de 45 min si es > (45 justos no cuenta)
        public const int Limite30Min = 1800;
        public const int Limite45Min = 2700;
    }
}
