# Simulador de tiempos de entrega

Proyecto final de Programación Paralela I. Simula entregas con tráfico aleatorio y compara una versión secuencial con una paralela (`Parallel.For`).

## Integrantes

| Integrante | Parte |
|---|---|
| Danuel Cuevas | Modelo, generación de escenarios, versión secuencial y validación |
| Arodis Abreu | Versiones paralelas |
| Jorge Daniel | Medición de tiempos e información del equipo |
| Yandel Paniagua | Informe y resultados |

Adrian se retiró de la materia y su parte (versión secuencial y validación) la asumió Danuel.

## Estado del avance

- Listo: modelo del tráfico, versión secuencial, versión paralela (con acumuladores locales y con lock), validación de resultados, medición y pruebas.
- Pendiente: pruebas de la versión paralela, informe final y presentación.

## Cómo ejecutarlo

Requiere el SDK de .NET 10.

```
dotnet run -c Release --project src/SimuladorEntregas
dotnet test
```

En Visual Studio: abrir `SimuladorEntregas.slnx`, seleccionar **Release** y ejecutar con Ctrl + F5.

Al ejecutarse se crea la carpeta `resultados` con `resultados_por_tamano.csv` y `resultados_por_hilos.csv`.
