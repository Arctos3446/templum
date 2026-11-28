// Lo que cambia cuando Templum corre como app de Android (.apk, con Capacitor) y no en un navegador.
// En el navegador nada de esto se usa: esApp es false y cada función sigue el camino web.
import { Capacitor, SystemBars, SystemBarsStyle } from '@capacitor/core'
import { App } from '@capacitor/app'
import { Directory, Encoding, Filesystem } from '@capacitor/filesystem'
import { KeepAwake } from '@capacitor-community/keep-awake'

export const esApp = Capacitor.isNativePlatform()

const CARPETA = 'Templum'

/** Guarda un archivo en Documentos/Templum del celular. Devuelve dónde quedó, para avisarle al usuario. */
export async function guardarEnDocumentos(nombre: string, contenido: string): Promise<string> {
  await Filesystem.writeFile({
    path: `${CARPETA}/${nombre}`,
    data: contenido,
    directory: Directory.Documents,
    encoding: Encoding.UTF8,
    recursive: true,
  })
  return `Documentos › ${CARPETA}`
}

/** Pantalla encendida durante el entrenamiento (en la app, el navegador no puede pedirlo). */
export function pantallaEncendida(activo: boolean) {
  void (activo ? KeepAwake.keepAwake() : KeepAwake.allowSleep()).catch(() => {})
}

/** Íconos de la barra de arriba (hora, batería) claros u oscuros según el tema de la app. */
export function estiloBarras(tema: 'auto' | 'oscuro' | 'claro') {
  if (!esApp) return
  const style = tema === 'oscuro' ? SystemBarsStyle.Dark : tema === 'claro' ? SystemBarsStyle.Light : SystemBarsStyle.Default
  void SystemBars.setStyle({ style }).catch(() => {})
}

/** Al arrancar la app: abrir aquí los enlaces de Templum (por ejemplo, una plantilla de rutinas). */
export function iniciarApp() {
  if (!esApp) return
  void App.addListener('appUrlOpen', ({ url }) => {
    try {
      const u = new URL(url)
      if (u.hash) window.location.hash = u.hash
    } catch {
      /* enlace raro: se ignora */
    }
  })
}
