// ==========================================
//                  DANUEL
// ==========================================

namespace SimuladorEntregas.Modelo
{
    public static class Simulador
    {
        // calcula el tiempo de un tramo segun el numero de trafico (0 a 99)
        public static int TiempoTramo(int tiempoBase, int trafico)
        {
            if (trafico <= 59)
            {
                return tiempoBase; // normal, se queda igual
            }
            else if (trafico <= 89)
            {
                return tiempoBase + tiempoBase / 2; // moderado, +50%
            }
            else
            {
                return tiempoBase * 2; // congestionado, se duplica
            }
        }

        // tiempo total de una entrega sumando los 3 tramos
        public static int SimularEntrega(int t1, int t2, int t3)
        {
            int total = TiempoTramo(Tramos.Tramo1, t1)
                      + TiempoTramo(Tramos.Tramo2, t2)
                      + TiempoTramo(Tramos.Tramo3, t3);
            return total;
        }

        // lo mismo pero sacando los numeros del arreglo
        // la simulacion "id" esta en las posiciones id*3, id*3+1 y id*3+2
        public static int SimularEntrega(byte[] escenarios, int id)
        {
            int pos = id * 3;
            return SimularEntrega(escenarios[pos], escenarios[pos + 1], escenarios[pos + 2]);
        }
    }
}
