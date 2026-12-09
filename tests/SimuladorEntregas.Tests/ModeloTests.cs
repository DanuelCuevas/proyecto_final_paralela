// ==========================================
//                  DANUEL
// ==========================================

using SimuladorEntregas.Datos;
using SimuladorEntregas.Modelo;

namespace SimuladorEntregas.Tests
{
    public class ModeloTests
    {
        [Fact]
        public void EjemploDelEnunciado()
        {
            // normal, moderado, congestionado = 8 + 18 + 10 = 36 min
            int segundos = Simulador.SimularEntrega(30, 75, 95);
            Assert.Equal(2160, segundos);

            Resultado r = new Resultado();
            r.Agregar(segundos);
            Assert.Equal(0, r.Hasta30);
            Assert.Equal(0, r.Mas45);
        }

        [Fact]
        public void LimitesDelTrafico()
        {
            Assert.Equal(480, Simulador.TiempoTramo(480, 59));
            Assert.Equal(720, Simulador.TiempoTramo(480, 60));
            Assert.Equal(720, Simulador.TiempoTramo(480, 89));
            Assert.Equal(960, Simulador.TiempoTramo(480, 90));
        }

        [Fact]
        public void MinimoYMaximo()
        {
            Assert.Equal(1500, Simulador.SimularEntrega(0, 0, 0));
            Assert.Equal(3000, Simulador.SimularEntrega(99, 99, 99));
        }

        [Fact]
        public void TreintaMinutosJustosSiCuenta()
        {
            int segundos = Simulador.SimularEntrega(0, 0, 90); // 480 + 720 + 600 = 1800
            Resultado r = new Resultado();
            r.Agregar(segundos);
            Assert.Equal(1, r.Hasta30);
        }

        [Fact]
        public void CuarentaYCincoJustosNoCuenta()
        {
            int segundos = Simulador.SimularEntrega(90, 90, 0); // 960 + 1440 + 300 = 2700
            Resultado r = new Resultado();
            r.Agregar(segundos);
            Assert.Equal(0, r.Mas45);
        }

        [Fact]
        public void MismaSemillaMismosDatos()
        {
            byte[] a = GeneradorEscenarios.Generar(1000, 5);
            byte[] b = GeneradorEscenarios.Generar(1000, 5);
            Assert.Equal(a, b);
        }

        [Fact]
        public void NumerosEntre0y99()
        {
            byte[] esc = GeneradorEscenarios.Generar(10000);
            Assert.Equal(30000, esc.Length);
            foreach (byte x in esc)
            {
                Assert.True(x <= 99);
            }
        }

        [Fact]
        public void CombinarDaLoMismoQueTodoJunto()
        {
            // asi va a trabajar la version paralela: cada hilo hace un pedazo y al final se juntan
            int n = 50000;
            byte[] esc = GeneradorEscenarios.Generar(n);

            Resultado todo = new Resultado();
            for (int i = 0; i < n; i++)
                todo.Agregar(Simulador.SimularEntrega(esc, i));

            Resultado total = new Resultado();
            int tam = n / 4;
            for (int p = 0; p < 4; p++)
            {
                Resultado parte = new Resultado();
                for (int i = p * tam; i < (p + 1) * tam; i++)
                    parte.Agregar(Simulador.SimularEntrega(esc, i));
                total = Resultado.Combinar(total, parte);
            }

            Assert.Equal(todo.Cantidad, total.Cantidad);
            Assert.Equal(todo.SumaSegundos, total.SumaSegundos);
            Assert.Equal(todo.Min, total.Min);
            Assert.Equal(todo.Max, total.Max);
            Assert.Equal(todo.Hasta30, total.Hasta30);
            Assert.Equal(todo.Mas45, total.Mas45);
        }

        [Fact]
        public void PromedioYPorcentaje()
        {
            Resultado r = new Resultado();
            r.Agregar(1500);
            r.Agregar(2160);
            Assert.Equal(30.50m, Estadisticas.PromedioMinutos(r));
            Assert.Equal(33.33m, Estadisticas.Porcentaje(1, 3));
            Assert.Equal(0m, Estadisticas.Porcentaje(5, 0)); // sin entregas no divide entre 0
        }
    }
}
