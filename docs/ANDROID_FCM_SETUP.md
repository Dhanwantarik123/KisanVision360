# Android APK push notification setup

The Flask project now contains FCM web-push registration and delivery scaffolding. A native Android APK requires Android-specific Firebase registration and Capacitor configuration; these depend on the final application ID and Firebase project and therefore cannot be safely pre-generated.

## Required owner-specific steps

1. Confirm the Android application ID used by your Capacitor project.
2. In Firebase Console, add an Android app with that exact application ID.
3. Download `google-services.json` and place it in the Android app module as required by the current Capacitor/Gradle project. Do not commit private project files to a public repository.
4. Add the official Capacitor Push Notifications plugin compatible with your installed Capacitor major version:
   ```powershell
   npm install @capacitor/push-notifications
   npx cap sync android
   ```
5. Follow the plugin's current Android setup instructions for notification permission on Android 13+, Google Services Gradle plugin, notification channel and manifest requirements.
6. In the Android app, request permission and register with `PushNotifications.register()`. Listen for `registration` and `registrationError`.
7. Send the returned FCM token to the authenticated Flask endpoint `/api/push/register` with JSON:
   ```json
   {"token":"FCM_DEVICE_TOKEN","platform":"android"}
   ```
8. Test foreground and background delivery on a real Android device. Emulator/device Google Play Services and notification permission affect results.

## Important

- This supplied ZIP did not contain a Capacitor project, Android directory, package manifest or `google-services.json` at inspection time.
- Do not copy a web FCM token flow as a substitute for the native Capacitor plugin flow.
- APK build and native push delivery remain pending until the project application ID and Firebase Android configuration are supplied and tested.
