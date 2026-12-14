# Visor Urbano Lavalleja · Procedencia y licencia

Visor Urbano Lavalleja es un **fork y adaptación funcional de código abierto** del proyecto original Visor Urbano para la Intendencia Departamental de Lavalleja, Uruguay. El Gobierno de Guadalajara, México, desarrolló la iniciativa original con apoyo del Mayors Challenge 2016 de Bloomberg Philanthropies. Ese reconocimiento corresponde al proyecto de Guadalajara. No implica patrocinio ni aval de la versión de Lavalleja.

## Código original

Estas son las revisiones de Visor Urbano consultadas para la adaptación.

| Componente | Revisión de origen | Licencia de la revisión |
| --- | --- | --- |
| Interfaz | [frontend · 1b033236](https://gitlab.com/visorurbano/frontend/-/tree/1b033236c197bb2b1465ff52dd420fb452ee4b51) | [LICENSE.txt](https://gitlab.com/visorurbano/frontend/-/blob/1b033236c197bb2b1465ff52dd420fb452ee4b51/LICENSE.txt) |
| API de trámites | [backend · b0e97045](https://gitlab.com/visorurbano/backend/-/tree/b0e97045051ea5d04534fc3ec2c0fa611adedbb4) | [LICENSE.txt](https://gitlab.com/visorurbano/backend/-/blob/b0e97045051ea5d04534fc3ec2c0fa611adedbb4/LICENSE.txt) |
| Servicio de capas | [layer-backend · cc996908](https://gitlab.com/visorurbano/layer-backend/-/tree/cc996908c4aaac2c69d25060308c354e49bfeb6d) | [LICENSE.txt](https://gitlab.com/visorurbano/layer-backend/-/blob/cc996908c4aaac2c69d25060308c354e49bfeb6d/LICENSE.txt) |

## Adaptación de Lavalleja

La adaptación tiene un historial Git propio. A partir de la funcionalidad y los contratos del proyecto original se reimplementaron la interfaz con React y Leaflet, la API con Flask y las consultas geográficas con PostGIS. Se adaptaron los padrones, las capas de Minas, la gestión de trámites y las herramientas de despliegue. El [inventario de procedencia](https://github.com/NebyX1/visorurbano/blob/daf2a6b5493bd0dc539e2b776f962895aff0aac6/docs/FUENTES.md) identifica las fuentes de referencia.

El 14 de diciembre de 2026 se separaron los componentes para su despliegue, se deshabilitó por defecto el acceso público a cuentas en modo de prueba y se incorporaron los enlaces a las fuentes y a la licencia en **Acerca de y créditos**.

El código fuente de esta versión está disponible en los repositorios de la Intendencia de Lavalleja.

- [Interfaz, mapa y recursos estáticos](https://github.com/IntendenciaDeLavalleja/visor-urbano-frontend)
- [API, base de datos y migraciones](https://github.com/IntendenciaDeLavalleja/visor-urbano-backend)

## Licencia

El código de esta adaptación se distribuye bajo la **GNU Affero General Public License, versión 3** (`AGPL-3.0-only`). [LICENSE.txt](LICENSE.txt) reproduce íntegramente el archivo de licencia de los tres componentes originales. El software se ofrece sin garantía, en los términos de esa licencia.

Las dependencias, las marcas y los datos cartográficos conservan sus respectivas licencias y avisos. El callejero incorpora datos de [OpenStreetMap y sus colaboradores](https://www.openstreetmap.org/copyright) bajo ODbL. La muestra de Minas utiliza datos públicos de la Intendencia Departamental de Lavalleja, IDE Uruguay y Dirección Nacional de Catastro bajo la [Licencia de Datos Abiertos de Uruguay](https://visualizador.ide.uy/descargas/datos/00_Licencia_de_datos_abiertos.pdf). Los [avisos de las dependencias de la interfaz](https://github.com/IntendenciaDeLavalleja/visor-urbano-frontend/blob/main/public/avisos.txt) se distribuyen con la aplicación.
