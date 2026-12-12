using SimuladorEntregas.Modelo;
using SimuladorEntregas.Procesamiento;
using SimuladorEntregas.Validacion;

namespace SimuladorEntregas.Tests
{
    public class SecuencialTests
    {
        [Fact]
        public void ProcesaTresEntregasConocidas()
        {
            byte[] escenarios = { 0, 0, 0, 30, 75, 95, 99, 99, 99 };

            Resultado r = new ProcesadorSecuencial().Procesar(escenarios);

            Assert.Equal(3, r.Cantidad);
            Assert.Equal(6660, r.SumaSegundos);
            Assert.Equal(1500, r.Min);
            Assert.Equal(3000, r.Max);
            Assert.Equal(1, r.Hasta30);
            Assert.Equal(1, r.Mas45);
        }

        [Fact]
        public void ComparadorDetectaDiferencias()
        {
            Resultado a = new Resultado();
            a.Agregar(1500);
            Resultado b = new Resultado();
            b.Agregar(1600);

            Assert.False(Comparador.Coinciden(a, b));
            Assert.Contains("SumaSegundos", Comparador.Diferencias(a, b));
            Assert.Contains("Min", Comparador.Diferencias(a, b));
        }

        [Fact]
        public void ComparadorConIgualesDiceCoinciden()
        {
            Resultado a = new Resultado();
            a.Agregar(2000);
            Resultado b = new Resultado();
            b.Agregar(2000);

            Assert.Equal("Coinciden", Comparador.Texto(a, b));
        }
    }
}
