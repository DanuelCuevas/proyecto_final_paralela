// ==========================================
//                  JORGE
// ==========================================

namespace SimuladorEntregas.Medicion
{
    public static class InfoEquipo
    {
        public static string Procesador()
        {
            if (OperatingSystem.IsWindows())
            {
                object? nombre = Microsoft.Win32.Registry.GetValue(
                    @"HKEY_LOCAL_MACHINE\HARDWARE\DESCRIPTION\System\CentralProcessor\0",
                    "ProcessorNameString", null);

                if (nombre != null)
                    return nombre.ToString()!.Trim();
            }

            return "Desconocido";
        }

        public static int NucleosLogicos()
        {
            return Environment.ProcessorCount;
        }
    }
}
