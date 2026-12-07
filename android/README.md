# MimaTuCV para Android

Abre https://mimatucv.vercel.app a pantalla completa con Chrome (Trusted Web Activity). Los cambios del sitio llegan solos; esta app solo se actualiza si cambia el nombre, el ícono o lo que pida Google Play.

## Publicar una versión

1. Sube `versionCode` y `versionName` en `app/build.gradle`.
2. En GitHub → Actions → **App de Android** → Run workflow. Descarga el artefacto `MimaTuCV-sin-firmar` y descomprímelo.
3. Fírmalo en tu computadora (necesitas Java). La clave nunca se sube a GitHub:

   ```bash
   jarsigner -keystore mimatucv-google-play.jks -signedjar MimaTuCV.aab app-release.aab mimatucv
   ```

4. Sube `MimaTuCV.aab` a Google Play Console.

`/.well-known/assetlinks.json` conecta la app con el sitio. La huella de Google Play va en la variable `ANDROID_HUELLAS` de Vercel.
