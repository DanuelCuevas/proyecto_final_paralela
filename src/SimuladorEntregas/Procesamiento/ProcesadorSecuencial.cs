using SimuladorEntregas.Modelo;

namespace SimuladorEntregas.Procesamiento
{
    public class ProcesadorSecuencial : IProcesador
    {
        public Resultado Procesar(byte[] escenarios)
        {
            int n = escenarios.Length / 3;
            Resultado resultado = new Resultado();

            for (int i = 0; i < n; i++)
            {
                int segundos = Simulador.SimularEntrega(escenarios, i);
                resultado.Agregar(segundos);
            }

            return resultado;
        }
    }
}
