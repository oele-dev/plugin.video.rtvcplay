# RTVCPlay para Kodi

[English](README.en.md)

Addon no oficial de Kodi para reproducir el catálogo gratuito de RTVCPlay en un televisor: películas, series, cortometrajes y los canales en vivo de RTVC (Señal Colombia, Canal Institucional y Radiónica). El addon consulta la misma API pública que utiliza rtvcplay.co y reproduce los contenidos con InputStream Adaptive, que ajusta la calidad al ancho de banda disponible.

RTVCPlay solo ofrece aplicaciones para dispositivos móviles. Este addon permite navegar el catálogo con el control remoto desde un TV box con Kodi.

## Capturas

| Menú principal | Catálogo | Reproducción |
|---|---|---|
| ![Menú principal con la sección En vivo y las 9 categorías](docs/screenshots/01-root.png) | ![Lista de películas de ficción con póster y sinopsis](docs/screenshots/02-films.png) | ![Reproducción en 1080 HD con H.264](docs/screenshots/03-playback.png) |

## Contenido, marca y alcance

- **Contenido.** Las películas, series y señales en vivo pertenecen a RTVC Sistema de Medios Públicos y a los terceros que le licencian sus obras. El addon no aloja ni copia contenido: reproduce los streams directamente desde los servidores de RTVC.
- **Marca.** RTVCPlay es una marca registrada de RTVC. Este proyecto no está afiliado a RTVC ni cuenta con su respaldo. El nombre se usa únicamente para identificar el servicio que se reproduce.
- **Cobertura.** La mayor parte del catálogo está restringida a Colombia. El addon no intenta eludir esa restricción.

## Requisitos

- Kodi 21 (Omega) o superior. Probado en Kodi 21.3 sobre un TV box con Android 11.
- Conexión a internet desde Colombia.
- InputStream Adaptive. Kodi lo instala automáticamente desde su repositorio oficial al instalar el addon.

## Instalación

El archivo `plugin.video.rtvcplay-<versión>.zip` se obtiene en la sección **Releases** del repositorio. El zip se instala sin descomprimir.

### Opción 1: memoria USB

1. Copiar el zip a una memoria USB.
2. Conectar la memoria al TV box.
3. En Kodi, ir a **Ajustes → Sistema → Add-ons**, activar **Fuentes desconocidas** y aceptar la advertencia.
4. Volver a **Add-ons**, seleccionar el ícono de la caja abierta (esquina superior izquierda) y elegir **Instalar desde un archivo zip**.
5. Seleccionar la memoria USB y el archivo zip.
6. Esperar la notificación de addon instalado.

### Opción 2: descarga desde el TV box

1. Descargar el zip desde **Releases** con el navegador del TV box. El archivo queda en la carpeta **Download**.
2. Seguir los pasos 3 a 6 de la opción 1, seleccionando la carpeta **Download** en el paso 5.
3. Si Kodi no muestra la carpeta, conceder el permiso de almacenamiento en Android: **Ajustes → Apps → Kodi → Permisos → Archivos y multimedia → Permitir**.

## Uso

El addon se encuentra en **Add-ons → Add-ons de video → RTVCPlay**.

- La primera entrada es **En vivo**. Le siguen las 9 categorías del catálogo.
- Las películas se reproducen al seleccionarlas. Las series abren su lista de capítulos.
- **Radio Nacional** e **Informativo** presentan fallas del lado de RTVC: el primero responde "acceso denegado" y el segundo no tiene señal. El addon muestra el error y continúa funcionando.

## Actualización

Instalar el zip de la nueva versión siguiendo el mismo procedimiento. Kodi reconoce el número de versión mayor como una actualización, por lo que no es necesario desinstalar la versión anterior.

## Solución de problemas

- **El menú no carga.** Verificar la conexión a internet y que ninguna VPN enrute el tráfico fuera de Colombia.
- **El menú carga, pero el video no inicia.** Verificar que InputStream Adaptive esté habilitado en **Add-ons → Mis add-ons → VideoPlayer InputStream**.
- **Aparece una notificación de error.** El detalle queda registrado en el log de Kodi con el prefijo `[RTVCPlay]`.

## Estructura del código

- `plugin.video.rtvcplay/resources/lib/rtvc.py`: cliente de la API pública, en Python estándar y sin dependencias de Kodi.
- `plugin.video.rtvcplay/main.py`: enrutador de Kodi. Construye los menús y entrega la URL del stream a InputStream Adaptive.

Para generar el zip:

```
zip -r plugin.video.rtvcplay-<versión>.zip plugin.video.rtvcplay -x '*.pyc' -x '*__pycache__*'
```

## Licencia

El código se distribuye bajo la licencia MIT (ver [LICENSE](LICENSE)). La licencia cubre únicamente el código y no otorga ningún derecho sobre el contenido, los streams, los nombres ni los logotipos de RTVC.
