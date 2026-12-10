using SimuladorEntregas.Modelo;

namespace SimuladorEntregas.Procesamiento
{
    // En esta clase hago la version paralela buena. La idea es que cada hilo
    // lleve su propia cuenta y que todo se junte una sola vez al final,
    // asi los hilos casi nunca tienen que esperarse entre ellos
    public class ProcesadorParalelo : IProcesador
    {
        // Cuantos hilos puedo usar como maximo. El -1 significa que no pongo
        // limite y dejo que .NET decida cuantos usar
        public int MaxHilos = -1;

        public Resultado Procesar(byte[] escenarios)
        {
            // Cada entrega usa 3 numeros del arreglo (uno por cada tramo),
            // por eso divido el tamano entre 3 para saber cuantas entregas hay
            int n = escenarios.Length / 3;

            // Aqui voy a guardar el total final. Es la unica variable compartida
            Resultado total = new Resultado();

            // Candado para que solo un hilo a la vez pueda tocar el total
            object candado = new object();

            // Aqui le pongo el limite de hilos que quiero usar
            ParallelOptions opciones = new ParallelOptions();
            opciones.MaxDegreeOfParallelism = MaxHilos;

            Parallel.For(0, n, opciones,

                // 1) Se ejecuta una vez por cada hilo: le doy su propio
                //    Resultado vacio, que nadie mas puede tocar
                () => new Resultado(),

                // 2) Se ejecuta por cada entrega: calculo el tiempo y lo sumo
                //    en el Resultado de mi hilo. Como es solo mio, aqui no
                //    necesito candado y no hay riesgo de pisar a otro hilo
                (i, estado, local) =>
                {
                    local.Agregar(Simulador.SimularEntrega(escenarios, i));
                    return local;
                },

                // 3) Se ejecuta una vez cuando cada hilo termina: ahora si uso
                //    el candado para sumar lo de mi hilo al total. Como esto
                //    pasa pocas veces (una por hilo) casi nadie espera
                local =>
                {
                    lock (candado)
                    {
                        total = Resultado.Combinar(total, local);
                    }
                });

            // Devuelvo el total con todo ya combinado
            return total;
        }
    }
}