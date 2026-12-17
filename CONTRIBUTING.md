# Contribuir

Este repositorio no usa issues. Los cambios y los reportes de errores llegan como pull requests.

## Reportar un error

Abre un pull request que corrija el error o, como mínimo, que muestre cómo reproducirlo. Si no sabes cómo arreglarlo, descríbeselo a un agente de código e intenta el pull request con su ayuda.

## Preguntas e ideas

Usa GitHub Discussions.

## Requisitos del pull request

- Título descriptivo.
- Descripción del problema y de la solución.
- Un solo tema por pull request.
- Rama de destino: `main`.
- Verificar que el código compila antes de enviarlo: `python3 -m py_compile plugin.video.rtvcplay/main.py plugin.video.rtvcplay/resources/lib/rtvc.py`.
- La opción **Allow edits by maintainers** debe estar activada. Los forks de organizaciones no la permiten, así que el fork debe ser personal.

Los pull requests en borrador no se revisan y se cierran tras 7 días sin actividad.

## Uso de IA

Se permite usar IA si el autor revisó, probó y entiende el código que envía. La descripción del pull request la escribe una persona: los pull requests con descripción generada por IA se cierran. Los envíos masivos hechos solo con IA se cierran sin revisión y pueden terminar en bloqueo.

## Vulnerabilidades

Nunca reportes una vulnerabilidad en un pull request ni en Discussions. Repórtala de forma privada desde la pestaña **Security** del repositorio, en **Report a vulnerability**.
