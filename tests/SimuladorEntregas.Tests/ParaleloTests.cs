using SimuladorEntregas.Datos;
using SimuladorEntregas.Modelo;
using SimuladorEntregas.Procesamiento;
using SimuladorEntregas.Validacion;

namespace SimuladorEntregas.Tests
{
    // Aqui compruebo que mis procesadores paralelos dan el mismo resultado
    // que el secuencial. Si algun hilo se pisara con otro, estas pruebas fallarian
    public class ParaleloTests
    {
        // Prueba 1: con distintas cantidades de simulaciones, el paralelo
        // tiene que dar exactamente lo mismo que el secuencial
        [Theory]
        [InlineData(1)]
        [InlineData(10000)]
        [InlineData(100000)]
        [InlineData(1000000)]
        public void ParaleloDaLoMismoQueSecuencial(int n)
        {
            // Genero los escenarios una sola vez y los uso en las dos versiones
            byte[] escenarios = GeneradorEscenarios.Generar(n);

            Resultado sec = new ProcesadorSecuencial().Procesar(escenarios);
            Resultado par = new ProcesadorParalelo().Procesar(escenarios);

            Assert.True(Comparador.Coinciden(sec, par), Comparador.Texto(sec, par));
        }

        // Prueba 2: el resultado no debe cambiar si uso 1, 2, 4 u 8 hilos
        [Theory]
        [InlineData(1)]
        [InlineData(2)]
        [InlineData(4)]
        [InlineData(8)]
        public void DaLoMismoConCualquierCantidadDeHilos(int hilos)
        {
            byte[] escenarios = GeneradorEscenarios.Generar(200000, 99);
            ProcesadorParalelo paralelo = new ProcesadorParalelo();
            paralelo.MaxHilos = hilos;

            Resultado sec = new ProcesadorSecuencial().Procesar(escenarios);
            Resultado par = paralelo.Procesar(escenarios);

            Assert.True(Comparador.Coinciden(sec, par), Comparador.Texto(sec, par));
        }

        // Prueba 3: una carrera de datos no siempre falla a la primera,
        // por eso repito la ejecucion 20 veces y reviso que siempre salga igual
        [Fact]
        public void RepetirVariasVecesSiempreDaLoMismo()
        {
            byte[] escenarios = GeneradorEscenarios.Generar(300000);
            Resultado esperado = new ProcesadorSecuencial().Procesar(escenarios);

            for (int i = 0; i < 20; i++)
            {
                Resultado par = new ProcesadorParalelo().Procesar(escenarios);
                Assert.True(Comparador.Coinciden(esperado, par), "Vuelta " + i + ": " + Comparador.Texto(esperado, par));
            }
        }

        // Prueba 4: la version ingenua (con candado en cada suma) tambien
        // tiene que dar el mismo resultado, aunque sea mas lenta
        [Fact]
        public void IngenuoTambienDaLoMismo()
        {
            byte[] escenarios = GeneradorEscenarios.Generar(100000);

            Resultado sec = new ProcesadorSecuencial().Procesar(escenarios);
            Resultado ing = new ProcesadorParaleloIngenuo().Procesar(escenarios);

            Assert.True(Comparador.Coinciden(sec, ing), Comparador.Texto(sec, ing));
        }
    }
}