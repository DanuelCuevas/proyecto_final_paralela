// ==========================================
//                  DANUEL
// ==========================================

using SimuladorEntregas.Modelo;

namespace SimuladorEntregas.Procesamiento
{
    // lo que acordamos: cada version recibe los escenarios y devuelve los totales
    public interface IProcesador
    {
        Resultado Procesar(byte[] escenarios);
    }
}
