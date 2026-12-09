using SimuladorEntregas.Modelo;

namespace SimuladorEntregas.Procesamiento
{
    // En esta clase hago la version paralela mas simple: uso varios hilos
    // para repartirme el trabajo, pero todos suman en el mismo lugar
    public class ProcesadorParaleloIngenuo : IProcesador
    {
        public Resultado Procesar(byte[] escenarios)
        {
            // Cada entrega usa 3 numeros del arreglo (uno por cada tramo),
            // por eso divido el tamano entre 3 para saber cuantas entregas hay
            int n = escenarios.Length / 3;

            // Aqui guardo los totales. Todos los hilos van a usar este mismo
            // objeto, por eso se le llama variable compartida
            Resultado total = new Resultado();

            // Este objeto es el candado que uso para que solo un hilo a la vez
            // pueda tocar el total
            object candado = new object();

            // Parallel.For reparte las entregas entre varios hilos
            Parallel.For(0, n, i =>
            {
                // Calculo el tiempo de una entrega. Esto es seguro hacerlo
                // en paralelo porque cada hilo solo lee sus propios numeros
                int segundos = Simulador.SimularEntrega(escenarios, i);

                // Aqui pongo el candado: si dos hilos sumaran al mismo tiempo,
                // se podria perder una suma y el resultado saldria mal.
                // Con el candado, un hilo suma y los demas esperan su turno
                lock (candado)
                {
                    total.Agregar(segundos);
                }
            });

            // Devuelvo los totales ya sumados
            return total;
        }
    }
}