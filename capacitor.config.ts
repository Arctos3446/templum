import type { CapacitorConfig } from '@capacitor/cli'

// App de Android (.apk). No trae la app adentro: abre la versión publicada en GitHub Pages,
// así cada cambio que se publica le llega sola (y funciona sin internet gracias al service worker).
// Sus datos viven dentro de la app, aparte de cualquier navegador.
const config: CapacitorConfig = {
  appId: 'io.github.arctos3446.templum',
  appName: 'Templum',
  webDir: 'android-web',
  server: {
    // TEMPLUM_URL solo se usa para probar con una copia local (npx vite preview + adb reverse).
    url: process.env.TEMPLUM_URL ?? 'https://arctos3446.github.io/templum/',
    cleartext: Boolean(process.env.TEMPLUM_URL),
    // Si la primera vez no hay internet, se muestra esta página (está en android-web/).
    errorPath: 'sin-conexion.html',
  },
  android: {
    backgroundColor: '#0D0A10',
  },
  plugins: {
    SystemBars: {
      insetsHandling: 'native',
      initialViewportFitValueHint: 'cover',
    },
  },
}

export default config
